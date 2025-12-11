"""
Error logs tablosunu kontrol et
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database import Database

def check_error_logs_table():
    """error_logs tablosunu kontrol et"""
    try:
        # Tabloyu kontrol et
        result = Database.execute_one("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = 'error_logs'
        """)
        
        if result:
            print("✅ error_logs tablosu mevcut!")
            
            # Kolonları kontrol et
            columns = Database.execute_query("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'error_logs'
                ORDER BY ordinal_position
            """)
            
            print("\n📋 Tablo Kolonları:")
            for col in columns:
                print(f"   - {col['column_name']}: {col['data_type']}")
            
            # Kayıt sayısı
            count = Database.execute_one("SELECT COUNT(*) as count FROM error_logs")
            print(f"\n📊 Toplam kayıt sayısı: {count['count']}")
            
        else:
            print("❌ error_logs tablosu bulunamadı!")
            
    except Exception as e:
        print(f"❌ Hata: {e}")
        import traceback
        traceback.print_exc()

def check_functions():
    """Error handling fonksiyonlarını kontrol et"""
    try:
        functions = Database.execute_query("""
            SELECT routine_name, routine_type
            FROM information_schema.routines
            WHERE routine_schema = 'public'
            AND routine_name IN (
                'generate_remainder_stock_code',
                'log_cutting_plan_changes',
                'update_updated_at_column',
                'check_stock_before_delete',
                'validate_order_item',
                'update_stock_status',
                'validate_optimization_session',
                'log_error'
            )
            ORDER BY routine_name
        """)
        
        if functions:
            print("\n✅ Error Handling Fonksiyonları:")
            for func in functions:
                print(f"   - {func['routine_name']} ({func['routine_type']})")
        else:
            print("\n❌ Error handling fonksiyonları bulunamadı!")
            
    except Exception as e:
        print(f"❌ Hata: {e}")

def check_triggers():
    """Trigger'ları kontrol et"""
    try:
        triggers = Database.execute_query("""
            SELECT trigger_name, event_object_table, action_timing, event_manipulation
            FROM information_schema.triggers
            WHERE trigger_schema = 'public'
            AND trigger_name IN (
                'check_stock_delete',
                'validate_order_item_trigger',
                'update_stock_status_trigger',
                'validate_optimization_session_trigger'
            )
            ORDER BY trigger_name
        """)
        
        if triggers:
            print("\n✅ Yeni Trigger'lar:")
            for trigger in triggers:
                print(f"   - {trigger['trigger_name']} on {trigger['event_object_table']} ({trigger['action_timing']} {trigger['event_manipulation']})")
        else:
            print("\n❌ Yeni trigger'lar bulunamadı!")
            
    except Exception as e:
        print(f"❌ Hata: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("ERROR HANDLING KONTROLÜ")
    print("=" * 60)
    
    check_error_logs_table()
    check_functions()
    check_triggers()
    
    print("\n" + "=" * 60)

