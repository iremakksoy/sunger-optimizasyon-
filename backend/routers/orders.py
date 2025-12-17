"""
Sipariş API endpoint'leri
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional, List
from models import OrderResponse
from services.order_service import OrderService
from database import Database
import sys
import os
import json
import pandas as pd

# Excel loader'ı import et
from excel_loader_backend import load_orders_from_excel

router = APIRouter(prefix="/orders", tags=["orders"])

@router.get("", response_model=List[dict])
async def get_orders(
    search: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """Tüm siparişleri getir"""
    try:
        orders = OrderService.get_all_orders(search, limit, offset)
        return [dict(order) for order in orders]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{order_id}", response_model=dict)
async def get_order(order_id: int):
    """Sipariş detayını getir"""
    try:
        order = OrderService.get_order_by_id(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Sipariş bulunamadı")
        return dict(order)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_orders(
    file: UploadFile = File(...),
    tolerance_min: float = Form(5.0),
    tolerance_max: float = Form(10.0)
):
    """Excel dosyasından sipariş yükle"""
    try:
        # Dosyayı geçici olarak kaydet
        import tempfile
        
        # Dosya içeriğini oku
        content = await file.read()
        
        # Dosya uzantısını belirle (case-insensitive)
        file_ext = '.xlsx'  # Varsayılan
        if file.filename:
            filename_lower = file.filename.lower()
            if filename_lower.endswith('.xls') and not filename_lower.endswith('.xlsx'):
                file_ext = '.xls'
            elif filename_lower.endswith('.xlsx'):
                file_ext = '.xlsx'
        
        # Geçici dosyayı oluştur
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        # Excel upload kaydı oluştur
        from datetime import datetime
        file_name = file.filename or f'upload_{datetime.now().strftime("%Y%m%d_%H%M%S")}.{file_ext}'
        upload_metadata = {
            'file_name': file_name,
            'file_size': len(content),
            'tolerance_min': tolerance_min,
            'tolerance_max': tolerance_max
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
                ('orders', file_name, len(content), None, json.dumps(upload_metadata))
            )
            upload_id = upload_result['id']
            print(f"📝 Excel upload kaydı oluşturuldu: ID={upload_id}, Dosya={file_name}")
        except Exception as e:
            print(f"⚠️ Upload kaydı oluşturulamadı: {e}")
            # Devam et, upload_id None kalacak
        
        try:
            # Excel'i yükle
            result = load_orders_from_excel(tmp_path, tolerance_min, tolerance_max, upload_id)
            
            # Upload kaydını güncelle
            if upload_id:
                inserted_orders = result.get('orders', 0)
                inserted_items = result.get('items', 0)
                skipped_items = result.get('skipped_items', 0)
                status = 'completed' if skipped_items == 0 else 'partial'
                Database.execute_query(
                    """
                    UPDATE excel_uploads 
                    SET status = %s, records_count = %s, error_message = %s
                    WHERE id = %s
                    """,
                    (status, inserted_orders, f"{skipped_items} item atlandı" if skipped_items > 0 else None, upload_id),
                    fetch=False
                )
            
            return {
                "message": result.get('message', 'Siparişler başarıyla yüklendi'),
                "orders": result.get('orders', 0),
                "items": result.get('items', 0),
                "skipped_items": result.get('skipped_items', 0)
            }
        except ValueError as e:
            # Upload kaydını failed olarak işaretle
            if upload_id:
                Database.execute_query(
                    "UPDATE excel_uploads SET status = 'failed', error_message = %s WHERE id = %s",
                    (str(e), upload_id),
                    fetch=False
                )
            # ValueError'ları (sütun bulunamadı gibi) özel olarak yakala
            import traceback
            error_msg = str(e) if str(e) and str(e).strip() else "Excel dosyası işlenirken hata oluştu"
            print(f"\n❌ ValueError: {error_msg}")
            print(traceback.format_exc())
            raise HTTPException(status_code=400, detail=error_msg)
        except Exception as e:
            # Diğer hatalar için detaylı mesaj
            import traceback
            error_type = type(e).__name__
            error_detail = str(e) if str(e) and str(e).strip() else f"Bilinmeyen hata ({error_type})"
            print(f"\n❌ Sipariş yükleme hatası ({error_type}): {error_detail}")
            print(traceback.format_exc())
            raise HTTPException(
                status_code=500, 
                detail=f"Sipariş yükleme hatası: {error_detail} (Tip: {error_type})"
            )
        finally:
            # Geçici dosyayı sil
            try:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
            except:
                pass
            
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e) if str(e) else f"Bilinmeyen hata: {type(e).__name__}"
        raise HTTPException(status_code=500, detail=f"Sipariş yükleme hatası: {error_msg}")

@router.delete("/{order_id}")
async def delete_order(order_id: int):
    """Sipariş sil (database'den tamamen sil - CASCADE ile order_items da silinir)"""
    try:
        from database import Database
        result = Database.execute_query(
            "DELETE FROM orders WHERE id = %s RETURNING id",
            (order_id,)
        )
        if not result:
            raise HTTPException(status_code=404, detail="Sipariş bulunamadı")
        return {"message": "Sipariş silindi"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bulk-delete")
async def bulk_delete_orders(request: dict):
    """Toplu sipariş silme"""
    try:
        from database import Database
        order_ids = request.get('order_ids', [])
        if not order_ids:
            raise HTTPException(status_code=400, detail="Sipariş ID'leri gerekli")
        
        deleted_count = Database.execute_query(
            "DELETE FROM orders WHERE id = ANY(%s)",
            (order_ids,),
            fetch=False
        )
        
        return {
            "message": f"{deleted_count} adet sipariş silindi",
            "deleted_count": deleted_count
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/all")
async def delete_all_orders():
    """Tüm sipariş kayıtlarını sil"""
    try:
        deleted_count = Database.execute_query("DELETE FROM orders", fetch=False)
        return {
            "message": f"Tüm sipariş kayıtları silindi ({deleted_count} adet)",
            "deleted_count": deleted_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/delete-from-excel")
async def delete_orders_from_excel(file: UploadFile = File(...)):
    """Excel dosyasından sipariş silme
    
    Excel formatı:
    - Sipariş No sütunu gerekli
    - İlgili sipariş numaralarına sahip siparişler silinir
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
            
            # Sipariş No sütununu bul
            order_no_col = None
            possible_cols = ['Sipariş No', 'SiparişNo', 'Order No', 'OrderNo', 'No', 'Fiş No', 'Fis No']
            for col in df.columns:
                col_lower = str(col).lower()
                if any(possible.lower() in col_lower for possible in possible_cols):
                    order_no_col = col
                    break
            
            if not order_no_col:
                raise HTTPException(status_code=400, detail="Sipariş No sütunu bulunamadı. Lütfen 'Sipariş No' veya benzeri bir sütun ekleyin.")
            
            # Sipariş numaralarını topla
            order_nos = df[order_no_col].dropna().astype(str).str.strip().tolist()
            order_nos = [no for no in order_nos if no and no != 'nan' and no != '']
            
            if not order_nos:
                return {
                    "message": "Silinecek sipariş bulunamadı",
                    "deleted_count": 0
                }
            
            # Sipariş ID'lerini bul
            from database import Database
            orders = Database.execute_query(
                "SELECT id FROM orders WHERE order_no = ANY(%s)",
                (order_nos,)
            )
            order_ids = [order['id'] for order in orders]
            
            if not order_ids:
                return {
                    "message": "Belirtilen sipariş numaralarına sahip sipariş bulunamadı",
                    "deleted_count": 0,
                    "requested_count": len(order_nos)
                }
            
            # Siparişleri sil
            deleted_count = Database.execute_query(
                "DELETE FROM orders WHERE id = ANY(%s)",
                (order_ids,),
                fetch=False
            )
            
            return {
                "message": f"{deleted_count} adet sipariş silindi",
                "deleted_count": deleted_count,
                "requested_count": len(order_nos),
                "found_count": len(order_ids)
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
        print(f"❌ Excel'den sipariş silme hatası: {error_msg}")
        raise HTTPException(status_code=500, detail=f"Excel'den sipariş silme hatası: {str(e)}")

@router.get("/debug/stats")
async def debug_order_stats():
    """Debug: Sipariş ve kalem istatistikleri"""
    try:
        # Toplam sipariş sayısı
        total_orders = Database.execute_one("SELECT COUNT(*) as count FROM orders")
        
        # Toplam order_items sayısı
        total_order_items = Database.execute_one("SELECT COUNT(*) as count FROM order_items")
        
        # Products ile eşleşen order_items sayısı
        matched_items = Database.execute_one("""
            SELECT COUNT(*) as count 
            FROM order_items oi
            INNER JOIN products p ON oi.product_id = p.id
        """)
        
        # Products ile eşleşmeyen order_items sayısı (product_id NULL veya product yok)
        unmatched_items = Database.execute_one("""
            SELECT COUNT(*) as count 
            FROM order_items oi
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE p.id IS NULL OR oi.product_id IS NULL
        """)
        
        # Toplam ürün sayısı
        total_products = Database.execute_one("SELECT COUNT(*) as count FROM products")
        
        # Örnek ürün kodları (ilk 10)
        sample_products = Database.execute_query("SELECT stock_code FROM products LIMIT 10")
        
        # Status bazında order_items dağılımı
        items_by_status = Database.execute_query("""
            SELECT status, COUNT(*) as count 
            FROM order_items 
            GROUP BY status
        """)
        
        # Son 10 order'ın kalem sayıları
        recent_orders_items = Database.execute_query("""
            SELECT 
                o.id, 
                o.order_no, 
                COUNT(oi.id) as item_count,
                COUNT(CASE WHEN p.id IS NOT NULL THEN 1 END) as matched_items,
                COUNT(CASE WHEN p.id IS NULL THEN 1 END) as unmatched_items
            FROM orders o
            LEFT JOIN order_items oi ON o.id = oi.order_id
            LEFT JOIN products p ON oi.product_id = p.id
            GROUP BY o.id, o.order_no
            ORDER BY o.id DESC
            LIMIT 10
        """)
        
        # Örnek order_items (product_id NULL olanlar)
        sample_unmatched = Database.execute_query("""
            SELECT 
                oi.id,
                oi.order_id,
                oi.product_id,
                oi.product_name,
                o.order_no,
                (SELECT stock_code FROM products WHERE id = oi.product_id) as matched_product_code
            FROM order_items oi
            LEFT JOIN orders o ON oi.order_id = o.id
            WHERE oi.product_id IS NULL
            LIMIT 5
        """)
        
        return {
            "total_orders": total_orders['count'] if total_orders else 0,
            "total_order_items": total_order_items['count'] if total_order_items else 0,
            "matched_order_items": matched_items['count'] if matched_items else 0,
            "unmatched_order_items": unmatched_items['count'] if unmatched_items else 0,
            "total_products": total_products['count'] if total_products else 0,
            "sample_products": [p['stock_code'] for p in sample_products] if sample_products else [],
            "items_by_status": {row['status']: row['count'] for row in items_by_status} if items_by_status else {},
            "recent_orders": [
                {
                    "order_id": row['id'],
                    "order_no": row['order_no'],
                    "total_items": row['item_count'],
                    "matched_items": row['matched_items'],
                    "unmatched_items": row['unmatched_items']
                }
                for row in recent_orders_items
            ] if recent_orders_items else [],
            "sample_unmatched_items": [
                {
                    "item_id": row['id'],
                    "order_id": row['order_id'],
                    "order_no": row['order_no'],
                    "product_id": row['product_id'],
                    "product_name": row['product_name'],
                    "matched_product_code": row['matched_product_code']
                }
                for row in sample_unmatched
            ] if sample_unmatched else []
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Debug istatistikleri alınamadı: {str(e)}")

