"""
Optimizasyon API endpoint'leri
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from models import OptimizationCreate, OptimizationResult, OptimizationSessionResponse
from services.optimization_service import OptimizationService
from database import Database

router = APIRouter(prefix="/optimization", tags=["optimization"])

async def run_optimization_task(session_id: int):
    """Arka planda optimizasyon çalıştır"""
    try:
        # Session'ı processing olarak işaretle
        Database.execute_query(
            "UPDATE optimization_sessions SET status = 'processing', started_at = CURRENT_TIMESTAMP WHERE id = %s",
            (session_id,),
            fetch=False
        )
        
        # Sipariş kalemlerini getir
        session = Database.execute_one(
            "SELECT order_ids FROM optimization_sessions WHERE id = %s",
            (session_id,)
        )
        
        if not session:
            return
        
        order_items = OptimizationService.get_order_items_for_optimization(session['order_ids'])
        
        # Kaynak ürünleri getir
        source_products = OptimizationService.get_available_source_products()
        
        # Optimizasyonu çalıştır
        plans = OptimizationService.optimize_cutting(order_items, source_products)
        
        # Planları kaydet
        if plans:
            OptimizationService.save_cutting_plans(session_id, plans)
        
        # Session'ı tamamlandı olarak işaretle
        Database.execute_query(
            "UPDATE optimization_sessions SET status = 'completed', completed_at = CURRENT_TIMESTAMP WHERE id = %s",
            (session_id,),
            fetch=False
        )
        
        # Rapor oluştur
        _generate_report(session_id)
        
    except Exception as e:
        print(f"Optimizasyon hatası: {e}")
        Database.execute_query(
            "UPDATE optimization_sessions SET status = 'failed' WHERE id = %s",
            (session_id,),
            fetch=False
        )

def _generate_report(session_id: int):
    """Optimizasyon raporu oluştur"""
    try:
        from services.report_service import ReportService
        ReportService.create_report(session_id)
    except Exception as e:
        print(f"Rapor oluşturma hatası: {e}")

@router.post("/create", response_model=OptimizationSessionResponse)
async def create_optimization(data: OptimizationCreate, background_tasks: BackgroundTasks):
    """Yeni optimizasyon session oluştur ve başlat"""
    try:
        session_id = OptimizationService.create_optimization_session(data)
        
        # Arka planda optimizasyonu başlat
        background_tasks.add_task(run_optimization_task, session_id)
        
        session = Database.execute_one(
            "SELECT * FROM optimization_sessions WHERE id = %s",
            (session_id,)
        )
        
        return OptimizationSessionResponse(
            id=session['id'],
            session_name=session['session_name'],
            order_ids=session['order_ids'],
            status=session['status'],
            started_at=session.get('started_at'),
            completed_at=session.get('completed_at')
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimizasyon oluşturulamadı: {str(e)}")

@router.get("/session/{session_id}", response_model=OptimizationSessionResponse)
async def get_optimization_session(session_id: int):
    """Optimizasyon session bilgisini getir"""
    try:
        session = Database.execute_one(
            "SELECT * FROM optimization_sessions WHERE id = %s",
            (session_id,)
        )
        if not session:
            raise HTTPException(status_code=404, detail="Session bulunamadı")
        
        return OptimizationSessionResponse(
            id=session['id'],
            session_name=session['session_name'],
            order_ids=session['order_ids'],
            status=session['status'],
            started_at=session.get('started_at'),
            completed_at=session.get('completed_at')
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{session_id}")
async def get_optimization_status(session_id: int):
    """Optimizasyon durumunu getir"""
    try:
        session = Database.execute_one(
            "SELECT status, started_at, completed_at FROM optimization_sessions WHERE id = %s",
            (session_id,)
        )
        if not session:
            raise HTTPException(status_code=404, detail="Session bulunamadı")
        
        return {
            "status": session['status'],
            "started_at": session.get('started_at'),
            "completed_at": session.get('completed_at')
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

