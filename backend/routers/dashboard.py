"""
Dashboard API endpoint'leri
"""
from fastapi import APIRouter
from models import DashboardStats
from database import Database

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/stats", response_model=DashboardStats)
async def get_stats():
    """Dashboard istatistiklerini getir"""
    try:
        total_orders = Database.execute_one("SELECT COUNT(*) as count FROM orders")['count']
        total_products = Database.execute_one("SELECT COUNT(*) as count FROM products")['count']
        total_optimizations = Database.execute_one("SELECT COUNT(*) as count FROM optimization_sessions")['count']
        total_cutting_plans = Database.execute_one("SELECT COUNT(*) as count FROM cutting_plans")['count']
        
        return DashboardStats(
            total_orders=total_orders,
            total_products=total_products,
            total_optimizations=total_optimizations,
            total_cutting_plans=total_cutting_plans
        )
    except Exception as e:
        return DashboardStats(
            total_orders=0,
            total_products=0,
            total_optimizations=0,
            total_cutting_plans=0
        )

