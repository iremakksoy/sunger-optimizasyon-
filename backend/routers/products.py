"""
Ürün API endpoint'leri
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional, List
from models import ProductResponse
from database import Database
import sys
import os

router = APIRouter(prefix="/products", tags=["products"])

@router.get("")
async def get_products(
    search: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """Tüm ürünleri getir"""
    try:
        query = "SELECT id, stock_code, stock_name, dns, width, length, height, unit FROM products WHERE 1=1"
        params = []
        
        if search:
            query += " AND (stock_code ILIKE %s OR stock_name ILIKE %s)"
            params.extend([f"%{search}%", f"%{search}%"])
        
        query += " ORDER BY stock_code LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        products = Database.execute_query(query, params if params else [limit, offset])
        return [dict(p) for p in products]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/count")
async def get_products_count(search: Optional[str] = None):
    """Toplam ürün sayısını getir"""
    try:
        query = "SELECT COUNT(*) as count FROM products WHERE 1=1"
        params = []
        
        if search:
            query += " AND (stock_code ILIKE %s OR stock_name ILIKE %s)"
            params.extend([f"%{search}%", f"%{search}%"])
        
        result = Database.execute_one(query, tuple(params) if params else None)
        return {"count": result['count']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{product_id}", response_model=dict)
async def get_product(product_id: int):
    """Ürün detayını getir"""
    try:
        product = Database.execute_one(
            "SELECT * FROM products WHERE id = %s",
            (product_id,)
        )
        if not product:
            raise HTTPException(status_code=404, detail="Ürün bulunamadı")
        return dict(product)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search")
async def search_products(q: str, limit: int = 20):
    """Ürün ara"""
    try:
        query = """
            SELECT id, stock_code, stock_name, dns, width, length, height, unit
            FROM products
            WHERE stock_code ILIKE %s OR stock_name ILIKE %s
            LIMIT %s
        """
        products = Database.execute_query(query, (f"%{q}%", f"%{q}%", limit))
        return [dict(p) for p in products]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_products(file: UploadFile = File(...)):
    """Excel dosyasından ürün kataloğu yükle"""
    try:
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="Sadece Excel dosyaları desteklenir")
        
        # Ana klasördeki excel_loader'ı kullan
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
        
        # Dosyayı geçici olarak kaydet
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # Excel loader'ı import et ve çalıştır
            from excel_loader import load_products_from_excel
            load_products_from_excel(tmp_path)
            return {"message": "Ürün kataloğu başarıyla yüklendi"}
        finally:
            # Geçici dosyayı sil
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Ürün yükleme hatası: {str(e)}")

@router.delete("/all")
async def delete_all_products():
    """TÜM ÜRÜN KATALOĞUNU SİL (DİKKATLİ KULLAN!)"""
    try:
        # Önce kaç kayıt olduğunu sayalım
        count_result = Database.execute_one("SELECT COUNT(*) as count FROM products")
        count = count_result['count'] if count_result else 0
        
        if count > 0:
            # Tüm ürün kayıtlarını sil
            Database.execute_query("DELETE FROM products", fetch=False)
        
        return {
            "message": f"Tüm ürün kataloğu silindi ({count} adet)",
            "deleted_count": count
        }
    except Exception as e:
        import traceback
        print(f"Tüm ürün silme hatası: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Tüm ürün silme hatası: {str(e)}")
