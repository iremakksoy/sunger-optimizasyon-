"""
Excel dosyasını detaylı incele
"""
import pandas as pd

excel_file = "test_siparis_dokumu.xlsx"

print(f"Excel dosyası analiz ediliyor: {excel_file}\n")

# İlk 20 satırı oku
df = pd.read_excel(excel_file, header=None, nrows=20)

print("="*80)
print("İLK 20 SATIR:")
print("="*80)
for i in range(min(20, len(df))):
    print(f"\nSatır {i+1}:")
    for j, val in enumerate(df.iloc[i]):
        if pd.notna(val):
            print(f"  Sütun {j+1}: {val}")

# Header'ı bulmaya çalış
print("\n" + "="*80)
print("HEADER ARAMA:")
print("="*80)

# Bazı yaygın header kelimelerini ara
header_keywords = ['Sipariş', 'sipariş', 'Siparis', 'SİPARİŞ', 
                   'RefKo', 'Tarihi', 'No', 'Cari', 'Ürün', 'Urun', 
                   'Ana', 'Mik', 'Miktar', 'Tarih']

for i in range(min(10, len(df))):
    row_values = [str(val) for val in df.iloc[i] if pd.notna(val)]
    matches = [kw for kw in header_keywords if any(kw in str(v) for v in row_values)]
    if matches:
        print(f"\nSatır {i+1} potansiyel header olabilir:")
        for j, val in enumerate(df.iloc[i]):
            if pd.notna(val):
                print(f"  Sütun {j+1}: '{val}'")
        print(f"  Eşleşen kelimeler: {matches}")

