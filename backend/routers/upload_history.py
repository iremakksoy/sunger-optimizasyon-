"""
Excel Yükleme Geçmişi API endpoint'leri
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from database import Database

router = APIRouter(prefix="/upload-history", tags=["upload-history"])

@router.get("")
async def get_upload_history(
    upload_type: Optional[str] = None,  # 'stock' veya 'orders'
    limit: int = 100,
    offset: int = 0
):
    """Yüklenen Excel dosyalarını listele"""
    try:
        query = """
            SELECT 
                eu.id,
                eu.upload_type,
                eu.file_name,
                eu.file_size,
                eu.uploaded_at,
                eu.records_count,
                eu.status,
                eu.error_message,
                eu.metadata,
                u.name as uploaded_by_name,
                u.email as uploaded_by_email,
                CASE 
                    WHEN eu.upload_type = 'stock' THEN 
                        (SELECT COUNT(*) FROM stock WHERE excel_upload_id = eu.id)
                    WHEN eu.upload_type = 'orders' THEN 
                        (SELECT COUNT(*) FROM orders WHERE excel_upload_id = eu.id)
                    ELSE 0
                END as current_records_count
            FROM excel_uploads eu
            LEFT JOIN users u ON eu.uploaded_by = u.id
            WHERE 1=1
        """
        params = []
        
        if upload_type:
            query += " AND eu.upload_type = %s"
            params.append(upload_type)
        
        query += " ORDER BY eu.uploaded_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        uploads = Database.execute_query(query, tuple(params) if params else None)
        
        return [dict(upload) for upload in uploads]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{upload_id}")
async def delete_upload_records(upload_id: int):
    """Bir Excel yüklemesinden oluşturulan tüm kayıtları sil"""
    try:
        # Upload kaydını kontrol et
        upload = Database.execute_one(
            "SELECT id, upload_type FROM excel_uploads WHERE id = %s",
            (upload_id,)
        )
        
        if not upload:
            raise HTTPException(status_code=404, detail="Excel yükleme kaydı bulunamadı")
        
        upload_type = upload['upload_type']
        deleted_count = 0
        
        if upload_type == 'stock':
            # Bu Excel'den yüklenen tüm stokları sil
            deleted_count = Database.execute_query(
                "DELETE FROM stock WHERE excel_upload_id = %s",
                (upload_id,),
                fetch=False
            )
        elif upload_type == 'orders':
            # Bu Excel'den yüklenen tüm siparişleri sil (CASCADE ile order_items da silinir)
            deleted_count = Database.execute_query(
                "DELETE FROM orders WHERE excel_upload_id = %s",
                (upload_id,),
                fetch=False
            )
        
        # Upload kaydını da sil
        Database.execute_query(
            "DELETE FROM excel_uploads WHERE id = %s",
            (upload_id,),
            fetch=False
        )
        
        return {
            "message": f"Excel yüklemesi ve {deleted_count} adet kayıt silindi",
            "upload_id": upload_id,
            "deleted_records_count": deleted_count
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/count")
async def get_upload_count(upload_type: Optional[str] = None):
    """Yükleme sayısını getir"""
    try:
        query = "SELECT COUNT(*) as count FROM excel_uploads WHERE 1=1"
        params = []
        
        if upload_type:
            query += " AND upload_type = %s"
            params.append(upload_type)
        
        result = Database.execute_one(query, tuple(params) if params else None)
        return {"count": result['count']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

