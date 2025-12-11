"""
Stok Yönetimi API endpoint'leri - STOCK Tablosu Kullanır
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional, List
from database import Database
from services.stock_service import StockService
from pydantic import BaseModel
import sys
import os
import pandas as pd
import tempfile

router = APIRouter(prefix="/stock", tags=["stock"])

class StockCreate(BaseModel):
    product_id: Optional[int] = None  # Ham süngerler için NULL olabilir
    quantity: int = 1
    width: Optional[float] = None  # Ham süngerler için zorunlu (product_id yoksa)
    length: Optional[float] = None  # Ham süngerler için zorunlu (product_id yoksa)
    height: Optional[float] = 0  # Opsiyonel, varsayılan 0
    stock_code: Optional[str] = None  # Opsiyonel, otomatik oluşturulabilir
    notes: Optional[str] = None

class StockUpdate(BaseModel):
    status: Optional[str] = None  # available, reserved, used, discarded
    notes: Optional[str] = None

@router.get("")
async def get_stock(
    search: Optional[str] = None,
    stock_type: Optional[str] = None,  # 'original' veya 'remainder'
    status: Optional[str] = None,  # 'available', 'reserved', 'used', 'discarded'
    limit: int = 100,
    offset: int = 0
):
    """STOCK tablosundan stok listesini getir"""
    try:
        query = """
            SELECT 
                s.id,
                s.stock_code,
                s.product_id,
                s.stock_type,
                s.width,
                s.length,
                s.height,
                s.source_cutting_plan_id,
                s.source_stock_id,
                s.status,
                s.notes,
                s.created_at,
                s.updated_at,
                p.stock_code as product_stock_code,
                p.stock_name as product_stock_name
            FROM stock s
            LEFT JOIN products p ON s.product_id = p.id
            WHERE 1=1
        """
        params = []
        
        if stock_type:
            query += " AND s.stock_type = %s"
            params.append(stock_type)
        
        if status:
            query += " AND s.status = %s"
            params.append(status)
        
        if search:
            query += " AND (s.stock_code ILIKE %s OR p.stock_code ILIKE %s OR p.stock_name ILIKE %s)"
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param])
        
        query += " ORDER BY s.created_at DESC, s.stock_type, s.width DESC, s.length DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        stock_items = Database.execute_query(query, tuple(params))
        return [dict(s) for s in stock_items]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/all-ids")
async def get_all_stock_ids(
    search: Optional[str] = None,
    stock_type: Optional[str] = None,
    status: Optional[str] = None
):
    """Tüm stok ID'lerini getir (seçim için)"""
    try:
        query = "SELECT s.id FROM stock s LEFT JOIN products p ON s.product_id = p.id WHERE 1=1"
        params = []
        
        if stock_type:
            query += " AND s.stock_type = %s"
            params.append(stock_type)
        
        if status:
            query += " AND s.status = %s"
            params.append(status)
        
        if search:
            query += " AND (s.stock_code ILIKE %s OR p.stock_code ILIKE %s OR p.stock_name ILIKE %s)"
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param])
        
        query += " ORDER BY s.id"
        
        stock_ids = Database.execute_query(query, tuple(params) if params else None)
        return {"ids": [row['id'] for row in stock_ids]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/count")
async def get_stock_count(
    search: Optional[str] = None,
    stock_type: Optional[str] = None,
    status: Optional[str] = None
):
    """STOCK tablosundaki toplam kayıt sayısını getir"""
    try:
        query = "SELECT COUNT(*) as count FROM stock s LEFT JOIN products p ON s.product_id = p.id WHERE 1=1"
        params = []
        
        if stock_type:
            query += " AND s.stock_type = %s"
            params.append(stock_type)
        
        if status:
            query += " AND s.status = %s"
            params.append(status)
        
        if search:
            query += " AND (s.stock_code ILIKE %s OR p.stock_code ILIKE %s OR p.stock_name ILIKE %s)"
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param])
        
        result = Database.execute_one(query, tuple(params) if params else None)
        return {"count": result['count']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{stock_id}")
async def get_stock_item(stock_id: int):
    """Stok detayını getir"""
    try:
        stock_item = StockService.get_stock_by_id(stock_id)
        if not stock_item:
            raise HTTPException(status_code=404, detail="Stok bulunamadı")
        return dict(stock_item)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("")
async def create_stock(stock_create: StockCreate):
    """Yeni stok ekle (ham blok)
    
    İki yöntem:
    1. product_id ile: Products tablosundan ürün seçerek ekleme
    2. Sadece boyutlarla: Ham sünger için product_id olmadan ekleme
    """
    try:
        # Validation: product_id yoksa, boyutlar zorunlu
        if not stock_create.product_id:
            if not stock_create.width or not stock_create.length:
                raise HTTPException(
                    status_code=400, 
                    detail="Ham sünger için En (width) ve Boy (length) zorunludur"
                )
        
        stock_ids = []
        
        # Eğer product_id varsa, ürün tablosundan ekle
        if stock_create.product_id:
            stock_ids = StockService.create_stock_from_product(
                product_id=stock_create.product_id,
                quantity=stock_create.quantity,
                width=stock_create.width,
                length=stock_create.length,
                height=stock_create.height if stock_create.height is not None else 0
            )
        else:
            # Ham sünger için product_id olmadan ekle
            for i in range(stock_create.quantity):
                stock_id = StockService.create_raw_stock(
                    width=stock_create.width,
                    length=stock_create.length,
                    height=stock_create.height if stock_create.height is not None else 0,
                    stock_code=stock_create.stock_code,
                    notes=stock_create.notes
                )
                stock_ids.append(stock_id)
        
        # Oluşturulan stokları getir
        created_stocks = []
        for stock_id in stock_ids:
            stock_item = StockService.get_stock_by_id(stock_id)
            if stock_item:
                created_stocks.append(dict(stock_item))
        
        return {
            "message": f"{len(stock_ids)} adet stok oluşturuldu",
            "stock_ids": stock_ids,
            "stocks": created_stocks
        }
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{stock_id}")
async def update_stock(stock_id: int, stock_update: StockUpdate):
    """Stok bilgisini güncelle"""
    try:
        # Stok var mı kontrol et
        stock_item = StockService.get_stock_by_id(stock_id)
        if not stock_item:
            raise HTTPException(status_code=404, detail="Stok bulunamadı")
        
        # Güncelleme yap
        updates = []
        params = []
        
        if stock_update.status:
            updates.append("status = %s")
            params.append(stock_update.status)
        
        if stock_update.notes is not None:
            updates.append("notes = %s")
            params.append(stock_update.notes)
        
        if updates:
            params.append(stock_id)
            query = f"""
                UPDATE stock 
                SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """
            Database.execute_query(query, tuple(params), fetch=False)
        
        # Güncellenmiş stok bilgisini getir
        updated_stock = StockService.get_stock_by_id(stock_id)
        return dict(updated_stock)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{stock_id}")
async def delete_stock(stock_id: int):
    """Stok kaydını sil (database'den tamamen sil)"""
    try:
        StockService.delete_stock(stock_id)
        return {"message": "Stok silindi"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class BulkDeleteRequest(BaseModel):
    stock_ids: List[int]

@router.post("/bulk-delete")
async def bulk_delete_stocks(request: BulkDeleteRequest):
    """Toplu stok silme"""
    try:
        deleted_count = StockService.delete_stocks_bulk(request.stock_ids)
        return {
            "message": f"{deleted_count} adet stok silindi",
            "deleted_count": deleted_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/all")
async def delete_all_stock():
    """TÜM STOK KAYITLARINI SİL (DİKKATLİ KULLAN!)"""
    try:
        deleted_count = StockService.delete_all_stock()
        return {
            "message": f"Tüm stok kayıtları silindi ({deleted_count} adet)",
            "deleted_count": deleted_count
        }
    except Exception as e:
        import traceback
        print(f"Tüm stok silme hatası: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Tüm stok silme hatası: {str(e)}")

@router.post("/delete-from-excel")
async def delete_stocks_from_excel(file: UploadFile = File(...)):
    """Excel dosyasından stok silme
    
    Excel formatı:
    - Stok Kodu sütunu gerekli
    - İlgili stok kodlarına sahip stoklar silinir
    """
    try:
        import tempfile
        import pandas as pd
        
        # Dosyayı geçici olarak kaydet
        content = await file.read()
        file_ext = '.xlsx' if file.filename and file.filename.lower().endswith('.xlsx') else '.xls'
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # Excel'i oku
            df = pd.read_excel(tmp_path)
            
            # Stok Kodu sütununu bul
            stock_code_col = None
            for col in df.columns:
                if 'kod' in str(col).lower() or 'code' in str(col).lower() or 'stok' in str(col).lower():
                    stock_code_col = col
                    break
            
            if not stock_code_col:
                raise HTTPException(status_code=400, detail="Stok Kodu sütunu bulunamadı. Lütfen 'Stok Kodu' veya benzeri bir sütun ekleyin.")
            
            # Stok kodlarını topla
            stock_codes = df[stock_code_col].dropna().astype(str).str.strip().tolist()
            stock_codes = [code for code in stock_codes if code and code != 'nan' and code != '']
            
            if not stock_codes:
                return {
                    "message": "Silinecek stok bulunamadı",
                    "deleted_count": 0
                }
            
            # Stokları sil
            deleted_count = StockService.delete_stocks_by_codes(stock_codes)
            
            return {
                "message": f"{deleted_count} adet stok silindi",
                "deleted_count": deleted_count,
                "requested_count": len(stock_codes)
            }
        finally:
            import os
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        print(f"❌ Excel'den stok silme hatası: {error_msg}")
        raise HTTPException(status_code=500, detail=f"Excel'den stok silme hatası: {str(e)}")

@router.post("/upload")
async def upload_stock(
    file: UploadFile = File(...),
    current_user: dict = None  # Auth'dan gelecek
):
    """Excel dosyasından stok yükle (STOCK tablosuna ham bloklar ekler)
    
    Desteklenen Excel formatları:
    
    1. Boyut bazlı format (Ham süngerler için):
       - En (Width): Zorunlu - Genişlik
       - Boy (Length): Zorunlu - Uzunluk
       - Yükseklik (Height): Opsiyonel - Varsayılan: 0
       - Miktar (Quantity): Zorunlu - Kaç adet stok oluşturulacak
       - Stok Kodu: Opsiyonel - Otomatik oluşturulabilir (HAM-YYYYMMDD-XXXXX)
       - Notlar: Opsiyonel
    
    2. Malzeme kodu bazlı format (ERP/Depo formatı):
       - Malzeme (Sınıfı) Kodu: Zorunlu - Products tablosundaki stock_code ile eşleşir
       - Fiili Stok: Zorunlu - M3 cinsinden stok miktarı
       - Malzeme (Sınıfı) Açıklaması: Opsiyonel - Notlar için kullanılır
    """
    try:
        # Dosya uzantısını kontrol et (case-insensitive)
        if file.filename:
            filename_lower = file.filename.lower()
            if not (filename_lower.endswith('.xlsx') or filename_lower.endswith('.xls')):
                raise HTTPException(
                    status_code=400, 
                    detail=f"Sadece Excel dosyaları (.xlsx, .xls) desteklenir. Yüklenen dosya: {file.filename}"
                )
        
        # Dosyayı geçici olarak kaydet
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        # Excel upload kaydı oluştur
        import json
        file_name = file.filename or f'upload_{pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        upload_user_id = current_user.get('id') if current_user else None
        upload_metadata = {
            'file_name': file_name,
            'file_size': len(content)
        }
        
        upload_id = None
        try:
            upload_result = Database.execute_one(
                """
                INSERT INTO excel_uploads (
                    upload_type, file_name, file_size, uploaded_by, metadata, status
                ) VALUES (%s, %s, %s, %s, %s, 'processing')
                RETURNING id
                """,
                ('stock', file_name, len(content), upload_user_id, json.dumps(upload_metadata))
            )
            upload_id = upload_result['id']
            print(f"📝 Excel upload kaydı oluşturuldu: ID={upload_id}, Dosya={file_name}")
        except Exception as e:
            print(f"⚠️ Upload kaydı oluşturulamadı: {e}")
            # Devam et, upload_id None kalacak
        
        try:
            # Excel dosyasını oku
            df = pd.read_excel(tmp_path)
            
            # Sütun adlarını normalize et
            df.columns = df.columns.str.strip()
            
            print(f"📋 Excel'deki sütunlar: {', '.join(df.columns.tolist())}")
            
            # Sütun bulma fonksiyonu
            def find_column(df, possible_names):
                for col in df.columns:
                    col_lower = str(col).lower().strip()
                    for name in possible_names:
                        if name.lower() in col_lower or col_lower in name.lower():
                            return col
                return None
            
            # FORMAT 1: Boyut bazlı format (En, Boy, Miktar)
            width_col = find_column(df, ['En', 'Width', 'Genişlik', 'En (cm)', 'Width (cm)'])
            length_col = find_column(df, ['Boy', 'Length', 'Uzunluk', 'Boy (cm)', 'Length (cm)'])
            height_col = find_column(df, ['Yükseklik', 'Height', 'Yük', 'Yükseklik (cm)', 'Height (cm)'])
            quantity_col = find_column(df, ['Miktar', 'Quantity', 'Adet', 'Mik'])
            
            # FORMAT 2: Malzeme kodu bazlı format (ERP formatı)
            material_code_col = find_column(df, [
                'Malzeme (Sınıfı) Kodu', 'Malzeme Kodu', 'Material Code', 
                'Malzeme Kodu', 'Stok Kodu', 'Stock Code', 'Ürün Kodu', 'Product Code'
            ])
            fiili_stok_col = find_column(df, [
                'Fiili Stok', 'FiiliStok', 'Actual Stock', 'Stok Miktarı', 
                'Stock Quantity', 'Mevcut Stok', 'Available Stock'
            ])
            material_desc_col = find_column(df, [
                'Malzeme (Sınıfı) Açıklaması', 'Malzeme Açıklaması', 'Material Description',
                'Açıklama', 'Description', 'Ürün Adı', 'Product Name'
            ])
            unit_col = find_column(df, [
                'Birim', 'Unit', 'Unit of Measure', 'UOM', 'Ölçü Birimi'
            ])
            
            stock_code_col = find_column(df, ['Stok Kodu', 'Stock Code', 'Stock_Code', 'Kod'])
            notes_col = find_column(df, ['Notlar', 'Notes', 'Açıklama', 'Note'])
            
            # Format tespiti
            if material_code_col and fiili_stok_col:
                # FORMAT 2: Malzeme kodu bazlı format
                print("📦 Format 2 tespit edildi: Malzeme kodu bazlı (ERP formatı)")
                print(f"   Malzeme Kodu sütunu: {material_code_col}")
                print(f"   Fiili Stok sütunu: {fiili_stok_col}")
                if unit_col:
                    print(f"   Birim sütunu: {unit_col}")
                print(f"📊 Toplam {len(df)} satır işlenecek...")
                try:
                    result = await _upload_stock_by_material_code(
                        df, material_code_col, fiili_stok_col, material_desc_col, unit_col, tmp_path, upload_id
                    )
                    print(f"✅ Format 2 işlemi tamamlandı: {result.get('created_count', 0)} adet stok eklendi")
                    if result.get('error_count', 0) > 0:
                        print(f"⚠️  {result.get('error_count', 0)} satır işlenirken hata oluştu")
                    
                    # Upload kaydını güncelle
                    if upload_id:
                        created_count = result.get('created_count', 0)
                        error_count = result.get('error_count', 0)
                        status = 'completed' if error_count == 0 else 'partial'
                        Database.execute_query(
                            """
                            UPDATE excel_uploads 
                            SET status = %s, records_count = %s, error_message = %s
                            WHERE id = %s
                            """,
                            (status, created_count, f"{error_count} hata" if error_count > 0 else None, upload_id),
                            fetch=False
                        )
                    
                    return result
                except Exception as e:
                    import traceback
                    error_msg = traceback.format_exc()
                    print(f"❌ Format 2 işlemi hatası: {error_msg}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"Stok yükleme hatası (Format 2): {str(e)}"
                    )
            elif width_col and length_col and quantity_col:
                # FORMAT 1: Boyut bazlı format
                print("📦 Format 1 tespit edildi: Boyut bazlı format")
                print(f"   En sütunu: {width_col}")
                print(f"   Boy sütunu: {length_col}")
                print(f"   Miktar sütunu: {quantity_col}")
                try:
                    result = await _upload_stock_by_dimensions(
                        df, width_col, length_col, height_col, quantity_col, stock_code_col, notes_col, tmp_path, upload_id
                    )
                    print(f"✅ Format 1 işlemi tamamlandı: {result.get('created_count', 0)} adet stok eklendi")
                    
                    # Upload kaydını güncelle
                    if upload_id:
                        created_count = result.get('created_count', 0)
                        error_count = result.get('error_count', 0)
                        status = 'completed' if error_count == 0 else 'partial'
                        Database.execute_query(
                            """
                            UPDATE excel_uploads 
                            SET status = %s, records_count = %s, error_message = %s
                            WHERE id = %s
                            """,
                            (status, created_count, f"{error_count} hata" if error_count > 0 else None, upload_id),
                            fetch=False
                        )
                    
                    return result
                except Exception as e:
                    import traceback
                    error_msg = traceback.format_exc()
                    print(f"❌ Format 1 işlemi hatası: {error_msg}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"Stok yükleme hatası (Format 1): {str(e)}"
                    )
            else:
                # Format tespit edilemedi
                missing_cols = []
                if not material_code_col and not width_col:
                    missing_cols.append('Malzeme Kodu VEYA En (Width)')
                if not fiili_stok_col and not length_col:
                    missing_cols.append('Fiili Stok VEYA Boy (Length)')
                if not quantity_col and not fiili_stok_col:
                    missing_cols.append('Miktar (Quantity) VEYA Fiili Stok')
                
                print(f"❌ Format tespit edilemedi. Mevcut sütunlar: {', '.join(df.columns.tolist())}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Excel formatı tespit edilemedi. Gerekli sütunlar bulunamadı: {', '.join(missing_cols)}\n\n"
                           f"Desteklenen formatlar:\n"
                           f"1. Boyut bazlı: En, Boy, Miktar (opsiyonel: Yükseklik, Stok Kodu, Notlar)\n"
                           f"2. Malzeme kodu bazlı: Malzeme (Sınıfı) Kodu, Fiili Stok (opsiyonel: Açıklama)\n\n"
                           f"Mevcut sütunlar: {', '.join(df.columns.tolist())}"
                )
            
        finally:
            # Geçici dosyayı sil
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Stok yükleme hatası: {str(e)}")

async def _upload_stock_by_dimensions(
    df, width_col, length_col, height_col, quantity_col, stock_code_col, notes_col, tmp_path, upload_id=None
):
    """Format 1: Boyut bazlı stok yükleme"""
    # Boş satırları temizle
    required_cols = [width_col, length_col, quantity_col]
    df = df.dropna(subset=[col for col in required_cols if col])
    
    # Veri tiplerini düzelt (virgülü noktaya çevir - Türkçe Excel desteği)
    def parse_number_safe(val):
        """Virgül ve nokta ayırıcılarını handle eder"""
        if pd.isna(val):
            return None
        if isinstance(val, str):
            # Türkçe format: 95,04 -> 95.04
            val = val.replace(',', '.').strip()
            # Binlik ayırıcıları temizle (1.234,56 -> 1234.56)
            if val.count('.') > 1:
                # Son nokta ondalık ayırıcı, diğerleri binlik
                parts = val.split('.')
                val = ''.join(parts[:-1]) + '.' + parts[-1]
        try:
            return float(val)
        except (ValueError, TypeError):
            return None
    
    # Virgülü noktaya çevir ve numeric yap
    df[width_col] = df[width_col].apply(parse_number_safe)
    df[length_col] = df[length_col].apply(parse_number_safe)
    df[quantity_col] = df[quantity_col].apply(lambda x: max(1, int(round(parse_number_safe(x) or 1))))
    
    if height_col:
        df[height_col] = df[height_col].apply(lambda x: parse_number_safe(x) or 0)
    
    # Stok eklemelerini yap
    created_count = 0
    error_items = []
    
    for idx, row in df.iterrows():
        try:
            width = float(row[width_col])
            length = float(row[length_col])
            quantity = max(1, int(row[quantity_col]))
            height = float(row[height_col]) if height_col and pd.notna(row[height_col]) else 0.0
            stock_code = str(row[stock_code_col]).strip() if stock_code_col and pd.notna(row[stock_code_col]) else None
            notes = str(row[notes_col]).strip() if notes_col and pd.notna(row[notes_col]) else None
            
            # Geçerli boyut kontrolü
            if pd.isna(width) or pd.isna(length) or width <= 0 or length <= 0:
                error_items.append(f"Satır {idx + 2}: Geçersiz boyutlar (En: {width}, Boy: {length})")
                continue
            
            # Stok oluştur
            for i in range(quantity):
                stock_id = StockService.create_raw_stock(
                    width=width,
                    length=length,
                    height=height,
                    stock_code=stock_code if i == 0 else None,  # Sadece ilk adet için stok kodu kullan
                    notes=notes,
                    excel_upload_id=upload_id
                )
                created_count += 1
                
        except Exception as e:
            error_items.append(f"Satır {idx + 2}: {str(e)}")
    
    return {
        "message": f"{created_count} adet ham sünger stoku eklendi (Boyut bazlı format)",
        "created_count": created_count,
        "errors": error_items[:10] if error_items else [],
        "error_count": len(error_items)
    }

async def _upload_stock_by_material_code(
    df, material_code_col, fiili_stok_col, material_desc_col, unit_col, tmp_path, upload_id=None
):
    """Format 2: Malzeme kodu bazlı stok yükleme (ERP formatı)"""
    # Boş satırları temizle
    df = df.dropna(subset=[material_code_col, fiili_stok_col])
    
    # Veri tiplerini düzelt (virgülü noktaya çevir - Türkçe Excel desteği)
    def parse_number_safe(val):
        """Virgül ve nokta ayırıcılarını handle eder"""
        if pd.isna(val):
            return None
        if isinstance(val, str):
            # Türkçe format: 95,04 -> 95.04
            val = val.replace(',', '.').strip()
            # Binlik ayırıcıları temizle (1.234,56 -> 1234.56)
            if val.count('.') > 1:
                # Son nokta ondalık ayırıcı, diğerleri binlik
                parts = val.split('.')
                val = ''.join(parts[:-1]) + '.' + parts[-1]
        try:
            return float(val)
        except (ValueError, TypeError):
            return None
    
    df[fiili_stok_col] = df[fiili_stok_col].apply(parse_number_safe)
    
    # Stok eklemelerini yap
    created_count = 0
    error_items = []
    skipped_items = []  # 0 stoklu satırlar için
    
    for idx, row in df.iterrows():
        try:
            material_code = str(row[material_code_col]).strip() if pd.notna(row[material_code_col]) else None
            fiili_stok_value = row[fiili_stok_col] if pd.notna(row[fiili_stok_col]) else None
            description = str(row[material_desc_col]).strip() if material_desc_col and pd.notna(row[material_desc_col]) else None
            
            # Birim bilgisini al (M3 veya AD/ADET)
            unit = None
            if unit_col and pd.notna(row[unit_col]):
                unit = str(row[unit_col]).strip().upper()
            
            if not material_code or material_code == 'nan' or material_code == '':
                continue  # Boş satırları atla
            
            # 0 veya negatif stokları hata olarak değil, atlanmış olarak işaretle
            if fiili_stok_value is None or fiili_stok_value <= 0:
                skipped_items.append(f"Satır {idx + 2}: Stok miktarı 0 veya geçersiz (Fiili Stok: {fiili_stok_value}) - Atlanıyor")
                continue
            
            # Products tablosundan ürünü bul
            product_query = """
                SELECT id, stock_code, width, length, height, stock_name
                FROM products
                WHERE stock_code = %s
                LIMIT 1
            """
            product = Database.execute_one(product_query, (material_code,))
            
            if not product:
                error_items.append(f"Satır {idx + 2}: Ürün bulunamadı - Malzeme Kodu: {material_code}")
                continue
            
            product_id = product['id']
            width = float(product['width']) if product['width'] and product['width'] > 0 else None
            length = float(product['length']) if product['length'] and product['length'] > 0 else None
            height = float(product['height']) if product['height'] and product['height'] > 0 else 1.0
            
            if not width or not length:
                error_items.append(
                    f"Satır {idx + 2}: Ürün boyut bilgisi eksik - "
                    f"Malzeme Kodu: {material_code}, En: {width}, Boy: {length}"
                )
                continue
            
            # Birim sütununa göre işlem yap
            # Eğer Birim = "M3" ise → M3'ten adete çevir
            # Eğer Birim = "AD" veya "ADET" ise → Direkt adet olarak kullan
            
            if unit in ['M3', 'M³', 'M^3', 'METREKÜP', 'METRE KÜP']:
                # M3 cinsinden, adete çevir
                # Hacim (cm³) = width * length * height
                # 1 m³ = 1,000,000 cm³
                volume_cm3 = width * length * height
                volume_m3_per_piece = volume_cm3 / 1000000  # cm³'den m³'e çevir
                
                if volume_m3_per_piece <= 0:
                    error_items.append(f"Satır {idx + 2}: Ürün hacmi geçersiz veya sıfır")
                    continue
                
                quantity = max(1, int(round(fiili_stok_value / volume_m3_per_piece)))
                print(f"  📦 {material_code}: {fiili_stok_value} m³ → {quantity} adet "
                      f"(En: {width}, Boy: {length}, Yük: {height} cm, Hacim/blok: {volume_m3_per_piece:.4f} m³)")
            else:
                # AD, ADET, veya birim belirtilmemişse → Direkt adet olarak kullan
                quantity = max(1, int(round(fiili_stok_value)))
                unit_display = unit if unit else "adet"
                print(f"  📦 {material_code}: {fiili_stok_value} {unit_display} (En: {width}, Boy: {length}, Yük: {height} cm)")
            
            
            # Çok büyük miktarlar için limit (performans için)
            MAX_STOCK_QUANTITY = 1000
            if quantity > MAX_STOCK_QUANTITY:
                print(f"  ⚠️  Uyarı: {quantity} adet çok fazla, {MAX_STOCK_QUANTITY} ile sınırlandırılıyor")
                quantity = MAX_STOCK_QUANTITY
            
            # Batch processing - büyük miktarlar için parça parça işle
            BATCH_SIZE = 100
            if quantity > BATCH_SIZE:
                print(f"  ⏳ Büyük miktar tespit edildi ({quantity} adet), batch işleme başlıyor...")
                processed_count = 0
                for batch_start in range(0, quantity, BATCH_SIZE):
                    batch_end = min(batch_start + BATCH_SIZE, quantity)
                    batch_quantity = batch_end - batch_start
                    
                    print(f"  📦 Batch: {batch_start+1}-{batch_end} / {quantity} işleniyor...")
                    
                    try:
                        batch_stock_ids = StockService.create_stock_from_product(
                            product_id=product_id,
                            quantity=batch_quantity,
                            width=width,
                            length=length,
                            height=height,
                            excel_upload_id=upload_id
                        )
                        processed_count += len(batch_stock_ids)
                    except Exception as batch_error:
                        error_items.append(f"Satır {idx + 2}: Batch hatası ({batch_start+1}-{batch_end}): {str(batch_error)}")
                        print(f"  ❌ Batch hatası: {batch_error}")
                        break
                
                stock_ids_count = processed_count
            else:
                # Normal işleme (küçük miktarlar)
                stock_ids = StockService.create_stock_from_product(
                    product_id=product_id,
                    quantity=quantity,
                    width=width,
                    length=length,
                    height=height,
                    excel_upload_id=upload_id
                )
                stock_ids_count = len(stock_ids)
            
            # Notları ekle (sadece küçük miktarlar için - batch'ler için gerek yok)
            final_count = stock_ids_count if 'stock_ids_count' in locals() and stock_ids_count > 0 else (len(stock_ids) if 'stock_ids' in locals() and stock_ids else 0)
            
            if final_count > 0 and quantity <= BATCH_SIZE:
                if description or fiili_stok_value:
                    unit_text = unit if unit else "adet"
                    notes = f"ERP'den yüklendi - {fiili_stok_value} {unit_text}"
                    if description:
                        notes += f" - {description}"
                    
                    # İlk stok kaydına not ekle
                    if 'stock_ids' in locals() and stock_ids:
                        Database.execute_query(
                            "UPDATE stock SET notes = %s WHERE id = %s",
                            (notes, stock_ids[0]),
                            fetch=False
                        )
            
            created_count += final_count
                
        except Exception as e:
            import traceback
            error_msg = traceback.format_exc()
            error_items.append(f"Satır {idx + 2}: {str(e)}")
            print(f"❌ Satır {idx + 2} hatası: {error_msg}")
    
    # Mesaj oluştur
    message_parts = [f"{created_count} adet stok eklendi (Malzeme kodu bazlı format)"]
    if skipped_items:
        message_parts.append(f"{len(skipped_items)} satır atlandı (0 veya geçersiz stok)")
    if error_items:
        message_parts.append(f"{len(error_items)} satır işlenirken hata oluştu")
    
    return {
        "message": ". ".join(message_parts),
        "created_count": created_count,
        "skipped_count": len(skipped_items),
        "errors": error_items[:10] if error_items else [],
        "error_count": len(error_items),
        "skipped": skipped_items[:5] if skipped_items else []  # İlk 5 atlanan satırı göster
    }
