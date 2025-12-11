# 🔧 PIP YÜKLEME HATASI ÇÖZÜMÜ

## ❌ Sorun

Python 3.13 kullanıyorsunuz ve `psycopg2-binary==2.9.9` paketi yüklenemiyor.

Hata mesajı:
```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xfd in position 3
```

## ✅ Çözüm

`psycopg2-binary==2.9.9` Python 3.13 ile tam uyumlu değil. 

### Çözüm 1: Güncellenmiş requirements.txt (Önerilen)

`backend/requirements.txt` dosyası güncellendi. Artık daha yeni versiyonları kullanacak.

**Şimdi tekrar deneyin:**

```powershell
cd backend
pip install -r requirements.txt
```

### Çözüm 2: Manuel Paket Yükleme

Eğer hala sorun yaşıyorsanız, paketleri tek tek yükleyin:

```powershell
cd backend

# Önce pip'i güncelleyin
python -m pip install --upgrade pip

# Paketleri yükleyin
pip install fastapi==0.104.1
pip install "uvicorn[standard]==0.24.0"
pip install psycopg2-binary
pip install pandas>=2.3.0
pip install openpyxl==3.1.2
pip install python-multipart==0.0.6
pip install pydantic==2.5.0
pip install python-dotenv==1.0.0
pip install sqlalchemy==2.0.23
pip install numpy>=1.26.0
pip install google-auth==2.23.4
pip install google-auth-oauthlib==1.1.0
pip install google-auth-httplib2==0.1.1
pip install PyJWT==2.8.0
pip install "python-jose[cryptography]==3.3.0"
pip install "passlib[bcrypt]==1.7.4"
```

### Çözüm 3: Python 3.11 veya 3.12 Kullanma (Alternatif)

Eğer yukarıdaki çözümler işe yaramazsa, Python 3.11 veya 3.12 kullanabilirsiniz:

1. Python 3.11 veya 3.12'yi indirin: https://www.python.org/downloads/
2. Virtual environment oluşturun:
   ```powershell
   python3.11 -m venv venv
   venv\Scripts\activate
   ```
3. Paketleri yükleyin:
   ```powershell
   pip install -r requirements.txt
   ```

## 📝 Not

`requirements.txt` dosyası güncellendi ve artık `psycopg2-binary>=2.9.9` kullanıyor. Bu, pip'in en uyumlu versiyonu otomatik seçmesini sağlar.

---

**Önemli:** Eğer sorun devam ederse, lütfen hata mesajının tamamını paylaşın.

