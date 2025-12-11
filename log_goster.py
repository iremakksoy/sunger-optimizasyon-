#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sünger Kesim Optimizasyonu - Log Görüntüleme Scripti
Projedeki tüm logları görüntülemek için kullanılır.
"""

import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Backend dizinine geç
backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
if os.path.exists(backend_dir):
    sys.path.insert(0, backend_dir)

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    from config import DB_CONFIG
except ImportError:
    print("❌ Backend modüllerine erişilemiyor. backend/config.py dosyasını kontrol edin.")
    sys.exit(1)

def print_header(title):
    """Başlık yazdır"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_section(title):
    """Bölüm başlığı yazdır"""
    print(f"\n📋 {title}")
    print("-" * 70)

def format_datetime(dt):
    """Tarih formatla"""
    if dt:
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    return "N/A"

def show_error_logs(limit=50, hours=None):
    """Error loglarını göster"""
    print_section("ERROR LOGS (Veritabanı Hataları)")
    
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        query = "SELECT * FROM error_logs"
        params = []
        
        if hours:
            query += " WHERE created_at > %s"
            params.append(datetime.now() - timedelta(hours=hours))
        
        query += " ORDER BY created_at DESC LIMIT %s"
        params.append(limit)
        
        cursor.execute(query, params)
        logs = cursor.fetchall()
        
        if not logs:
            print("✅ Hiç error log yok!")
            return
        
        print(f"📊 Toplam {len(logs)} adet error log bulundu:\n")
        
        for i, log in enumerate(logs, 1):
            print(f"{i}. [{format_datetime(log['created_at'])}]")
            print(f"   Tip: {log['error_type']}")
            print(f"   Tablo: {log['table_name'] or 'N/A'}")
            print(f"   Fonksiyon: {log['function_name'] or 'N/A'}")
            print(f"   Mesaj: {log['error_message'][:100]}...")
            if log['error_detail']:
                print(f"   Detay: {log['error_detail'][:100]}...")
            print()
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error logları yüklenirken hata: {e}")

def show_cutting_plan_logs(limit=50, hours=None):
    """Kesim planı loglarını göster"""
    print_section("CUTTING PLAN LOGS (Kesim Planı Değişiklikleri)")
    
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        query = """
            SELECT 
                cpl.*,
                cp.plan_no,
                cp.optimization_session_id
            FROM cutting_plan_logs cpl
            LEFT JOIN cutting_plans cp ON cpl.cutting_plan_id = cp.id
        """
        params = []
        
        if hours:
            query += " WHERE cpl.created_at > %s"
            params.append(datetime.now() - timedelta(hours=hours))
        
        query += " ORDER BY cpl.created_at DESC LIMIT %s"
        params.append(limit)
        
        cursor.execute(query, params)
        logs = cursor.fetchall()
        
        if not logs:
            print("✅ Hiç cutting plan log yok!")
            return
        
        print(f"📊 Toplam {len(logs)} adet cutting plan log bulundu:\n")
        
        for i, log in enumerate(logs, 1):
            print(f"{i}. [{format_datetime(log['created_at'])}]")
            print(f"   Plan No: {log['plan_no'] or 'N/A'}")
            print(f"   Tip: {log['log_type']}")
            print(f"   Mesaj: {log['log_message'] or 'N/A'}")
            if log['created_by']:
                print(f"   Kullanıcı: {log['created_by']}")
            print()
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Cutting plan logları yüklenirken hata: {e}")

def show_recent_optimizations(limit=10):
    """Son optimizasyonları göster"""
    print_section("OPTIMIZATION SESSIONS (Son Optimizasyonlar)")
    
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        query = """
            SELECT 
                os.*,
                COUNT(cp.id) as cutting_plan_count
            FROM optimization_sessions os
            LEFT JOIN cutting_plans cp ON os.id = cp.optimization_session_id
            GROUP BY os.id
            ORDER BY os.created_at DESC
            LIMIT %s
        """
        
        cursor.execute(query, (limit,))
        sessions = cursor.fetchall()
        
        if not sessions:
            print("✅ Hiç optimizasyon session yok!")
            return
        
        print(f"📊 Toplam {len(sessions)} adet optimization session bulundu:\n")
        
        for i, session in enumerate(sessions, 1):
            print(f"{i}. [{format_datetime(session['created_at'])}]")
            print(f"   Session: {session['session_name']}")
            print(f"   Durum: {session['status']}")
            print(f"   Kesim Planı Sayısı: {session['cutting_plan_count']}")
            print()
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Optimization session'ları yüklenirken hata: {e}")

def show_statistics():
    """Log istatistiklerini göster"""
    print_section("LOG İSTATİSTİKLERİ")
    
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Error log sayısı
        cursor.execute("SELECT COUNT(*) as count FROM error_logs")
        error_count = cursor.fetchone()['count']
        
        # Bugünkü error log sayısı
        cursor.execute("""
            SELECT COUNT(*) as count 
            FROM error_logs 
            WHERE created_at >= CURRENT_DATE
        """)
        today_error_count = cursor.fetchone()['count']
        
        # Cutting plan log sayısı
        cursor.execute("SELECT COUNT(*) as count FROM cutting_plan_logs")
        cutting_log_count = cursor.fetchone()['count']
        
        # Bugünkü cutting plan log sayısı
        cursor.execute("""
            SELECT COUNT(*) as count 
            FROM cutting_plan_logs 
            WHERE created_at >= CURRENT_DATE
        """)
        today_cutting_log_count = cursor.fetchone()['count']
        
        # Son error log tarihi
        cursor.execute("""
            SELECT MAX(created_at) as last_error 
            FROM error_logs
        """)
        last_error = cursor.fetchone()['last_error']
        
        # Son cutting plan log tarihi
        cursor.execute("""
            SELECT MAX(created_at) as last_log 
            FROM cutting_plan_logs
        """)
        last_cutting_log = cursor.fetchone()['last_log']
        
        print(f"📊 Toplam Error Log: {error_count}")
        print(f"📊 Bugünkü Error Log: {today_error_count}")
        print(f"📊 Son Error Log: {format_datetime(last_error)}")
        print()
        print(f"📊 Toplam Cutting Plan Log: {cutting_log_count}")
        print(f"📊 Bugünkü Cutting Plan Log: {today_cutting_log_count}")
        print(f"📊 Son Cutting Plan Log: {format_datetime(last_cutting_log)}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ İstatistikler yüklenirken hata: {e}")

def main():
    """Ana fonksiyon"""
    print_header("📋 PROJE LOGLARI GÖRÜNTÜLEME")
    
    print("\n🔍 Log türlerini seçin:")
    print("  1. Error Logs (Veritabanı hataları)")
    print("  2. Cutting Plan Logs (Kesim planı değişiklikleri)")
    print("  3. Optimization Sessions (Son optimizasyonlar)")
    print("  4. İstatistikler")
    print("  5. Hepsini Göster")
    print("  0. Çıkış")
    
    choice = input("\nSeçiminiz (0-5): ").strip()
    
    if choice == "0":
        print("\n👋 Çıkılıyor...")
        return
    
    limit_input = input("Kaç kayıt gösterilsin? (Varsayılan: 50): ").strip()
    limit = int(limit_input) if limit_input.isdigit() else 50
    
    hours_input = input("Son kaç saatlik loglar? (Boş = tümü, örn: 24): ").strip()
    hours = int(hours_input) if hours_input.isdigit() else None
    
    if choice == "1":
        show_error_logs(limit=limit, hours=hours)
    elif choice == "2":
        show_cutting_plan_logs(limit=limit, hours=hours)
    elif choice == "3":
        show_recent_optimizations(limit=limit)
    elif choice == "4":
        show_statistics()
    elif choice == "5":
        show_statistics()
        show_error_logs(limit=limit, hours=hours)
        show_cutting_plan_logs(limit=limit, hours=hours)
        show_recent_optimizations(limit=10)
    else:
        print("❌ Geçersiz seçim!")
        return
    
    print("\n" + "="*70)
    print("✅ İşlem tamamlandı!")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 İşlem iptal edildi. Çıkılıyor...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Hata: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

