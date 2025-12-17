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
        print(f"🔄 Optimizasyon başlatılıyor: Session ID = {session_id}")
        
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
            print(f"❌ Session bulunamadı: {session_id}")
            return
        
        print(f"📦 Sipariş kalemleri getiriliyor: {session['order_ids']}")
        order_items = OptimizationService.get_order_items_for_optimization(session['order_ids'])
        print(f"✅ {len(order_items)} sipariş kalemi bulundu")
        
        if not order_items:
            print("⚠️  Sipariş kalemi bulunamadı! Optimizasyon yapılamayacak.")
            Database.execute_query(
                "UPDATE optimization_sessions SET status = 'failed', completed_at = CURRENT_TIMESTAMP WHERE id = %s",
                (session_id,),
                fetch=False
            )
            print("❌ Optimizasyon başarısız: Sipariş kalemi bulunamadı. Siparişler silinmedi, ürün kataloğunu kontrol edin.")
            return
        
        # Kaynak ürünleri getir
        source_products = OptimizationService.get_available_source_products()
        print(f"📦 {len(source_products)} kaynak ürün bulundu")
        
        # Optimizasyonu çalıştır
        print("🔧 Optimizasyon çalıştırılıyor...")
        plans = OptimizationService.optimize_cutting(order_items, source_products)
        print(f"✅ {len(plans)} kesim planı oluşturuldu")
        
        # Planları kaydet
        if plans:
            OptimizationService.save_cutting_plans(session_id, plans)
            print(f"💾 {len(plans)} plan kaydedildi")
        else:
            print("⚠️  Hiç plan oluşturulamadı")
        
        # Session'ı tamamlandı olarak işaretle
        Database.execute_query(
            "UPDATE optimization_sessions SET status = 'completed', completed_at = CURRENT_TIMESTAMP WHERE id = %s",
            (session_id,),
            fetch=False
        )
        
        # Rapor oluştur (plan olsun ya da olmasın)
        print("📊 Rapor oluşturuluyor...")
        _generate_report(session_id)
        
        print(f"✅ Optimizasyon tamamlandı: Session ID = {session_id}")
        
    except Exception as e:
        print(f"❌ Optimizasyon hatası: {e}")
        import traceback
        traceback.print_exc()
        Database.execute_query(
            "UPDATE optimization_sessions SET status = 'failed', completed_at = CURRENT_TIMESTAMP WHERE id = %s",
            (session_id,),
            fetch=False
        )

def _generate_report(session_id: int):
    """Optimizasyon raporu oluştur"""
    try:
        from services.report_service import ReportService
        ReportService.create_report(session_id)
        print(f"✅ Rapor oluşturuldu: Session ID = {session_id}")
    except Exception as e:
        print(f"❌ Rapor oluşturma hatası: {e}")
        import traceback
        traceback.print_exc()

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

