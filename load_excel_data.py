"""
Excel dosyalarını otomatik olarak veritabanına yükle
"""

import os
import sys

# Excel dosya yolları
PRODUCT_EXCEL = "Produc.xlsx"
ORDER_EXCEL = "test_siparis_dokumu.xlsx"

# excel_loader.py'den fonksiyonları import et
from excel_loader import load_products_from_excel, load_orders_from_excel, DB_CONFIG

def main():
    print("=" * 60)
    print("EXCEL DOSYALARINI VERİTABANINA YÜKLEME")
    print("=" * 60)
    print()
    
    # Dosyaların varlığını kontrol et
    if not os.path.exists(PRODUCT_EXCEL):
        print(f"✗ Product Excel dosyası bulunamadı: {PRODUCT_EXCEL}")
        print("Lütfen dosyanın mevcut olduğundan emin olun.")
        return False
    
    if not os.path.exists(ORDER_EXCEL):
        print(f"✗ Sipariş Excel dosyası bulunamadı: {ORDER_EXCEL}")
        print("Lütfen dosyanın mevcut olduğundan emin olun.")
        return False
    
    print(f"✓ Product Excel: {PRODUCT_EXCEL}")
    print(f"✓ Sipariş Excel: {ORDER_EXCEL}")
    print()
    
    # Tolerans ayarları
    tolerance_min = 5.0
    tolerance_max = 10.0
    
    print(f"Tolerans ayarları: %{tolerance_min} - %{tolerance_max}")
    print()
    
    try:
        # 1. Ürün kataloğunu yükle
        print("-" * 60)
        print("1. ÜRÜN KATALOĞU YÜKLENİYOR...")
        print("-" * 60)
        load_products_from_excel(PRODUCT_EXCEL)
        print()
        
        # 2. Siparişleri yükle
        print("-" * 60)
        print("2. SİPARİŞLER YÜKLENİYOR...")
        print("-" * 60)
        load_orders_from_excel(ORDER_EXCEL, tolerance_min, tolerance_max)
        print()
        
        print("=" * 60)
        print("✓ TÜM VERİLER BAŞARIYLA YÜKLENDİ!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n✗ HATA: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

