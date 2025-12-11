"""
Hızlı backend başlatma - Minimum kontrollerle
"""
import sys
import os

# Gerekli modülleri kontrol et
try:
    import fastapi
    import uvicorn
except ImportError as e:
    print(f"✗ Eksik modül: {e}")
    print("\nYüklemek için:")
    print("pip install fastapi uvicorn[standard]")
    sys.exit(1)

# Backend'i başlat
if __name__ == "__main__":
    print("=" * 60)
    print("BACKEND BAŞLATILIYOR...")
    print("=" * 60)
    print("\nBackend: http://localhost:8000")
    print("API Docs: http://localhost:8000/docs")
    print("\nÇıkmak için Ctrl+C\n")
    print("=" * 60)
    print()
    
    try:
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=False  # İlk başlatmada reload kapatıldı
        )
    except KeyboardInterrupt:
        print("\n\nBackend durduruldu.")
    except Exception as e:
        print(f"\n✗ Hata: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

