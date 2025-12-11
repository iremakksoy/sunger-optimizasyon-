"""
Rapor API endpoint'leri
"""
from fastapi import APIRouter, HTTPException
from database import Database

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/session/{session_id}")
async def get_report_by_session(session_id: int):
    """Session'a ait raporu getir"""
    try:
        report = Database.execute_one(
            "SELECT * FROM optimization_reports WHERE optimization_session_id = %s",
            (session_id,)
        )
        if not report:
            raise HTTPException(status_code=404, detail="Rapor bulunamadı")
        return dict(report)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary")
async def get_summary():
    """Genel özet rapor"""
    try:
        stats = Database.execute_one("""
            SELECT 
                COUNT(DISTINCT o.id) as total_orders,
                COUNT(DISTINCT p.id) as total_products,
                COUNT(DISTINCT os.id) as total_optimizations,
                COUNT(DISTINCT cp.id) as total_cutting_plans
            FROM orders o
            CROSS JOIN products p
            CROSS JOIN optimization_sessions os
            CROSS JOIN cutting_plans cp
        """)
        
        # Gerçek istatistikler
        total_orders = Database.execute_one("SELECT COUNT(*) as count FROM orders")['count']
        total_products = Database.execute_one("SELECT COUNT(*) as count FROM products")['count']
        total_optimizations = Database.execute_one("SELECT COUNT(*) as count FROM optimization_sessions")['count']
        total_cutting_plans = Database.execute_one("SELECT COUNT(*) as count FROM cutting_plans")['count']
        
        return {
            "total_orders": total_orders,
            "total_products": total_products,
            "total_optimizations": total_optimizations,
            "total_cutting_plans": total_cutting_plans
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

