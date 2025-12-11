"""
Pydantic modelleri - API request/response
"""
from pydantic import BaseModel
from typing import List, Optional
from datetime import date, datetime

# Order Models
class OrderItemCreate(BaseModel):
    product_stock_code: str
    product_name: str
    quantity: int

class OrderCreate(BaseModel):
    order_ref_code: str
    order_date: date
    delivery_date: date
    order_no: str
    customer_code: str
    customer_name: str
    tolerance_min: float = 5.0
    tolerance_max: float = 10.0
    items: List[OrderItemCreate]

class OrderResponse(BaseModel):
    id: int
    order_ref_code: str
    order_date: date
    delivery_date: date
    order_no: str
    customer_name: str
    status: str
    tolerance_min: float
    tolerance_max: float

# Optimization Models
class OptimizationCreate(BaseModel):
    session_name: str
    order_ids: List[int]
    optimization_type: str = 'minimize_waste'

class OptimizationSessionResponse(BaseModel):
    id: int
    session_name: str
    order_ids: List[int]
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

class CuttingPlanItem(BaseModel):
    order_item_id: int
    position_x: float
    position_y: float
    position_z: float = 0.0  # 3D kesim için Z pozisyonu
    cut_width: float
    cut_length: float
    cut_height: float  # 3D kesim için yükseklik
    cut_quantity: int
    rotation: int = 0  # 2D rotation (0, 90, 180, 270) - 3D için genişletilebilir

class CuttingPlan(BaseModel):
    plan_no: str
    source_product_id: Optional[int] = None
    source_stock_id: Optional[int] = None  # STOCK tablosundan hangi stok kullanıldı
    source_width: float
    source_length: float
    source_height: float  # 3D kesim için yükseklik
    waste_percentage: float
    waste_area: float  # Geriye dönük uyumluluk için (2D)
    total_area: float  # Geriye dönük uyumluluk için (2D)
    used_area: float  # Geriye dönük uyumluluk için (2D)
    waste_volume: float = 0.0  # 3D kesim için fire hacmi
    total_volume: float = 0.0  # 3D kesim için toplam hacim
    used_volume: float = 0.0  # 3D kesim için kullanılan hacim
    items: List[CuttingPlanItem]

class OptimizationResult(BaseModel):
    session_id: int
    total_plans: int
    total_waste_percentage: float
    total_waste_area: float
    plans: List[CuttingPlan]

# Product Models
class ProductResponse(BaseModel):
    id: int
    stock_code: str
    stock_name: str
    dns: Optional[int]
    width: float
    length: float
    height: float
    unit: str

# Dashboard Models
class DashboardStats(BaseModel):
    total_orders: int
    total_products: int
    total_optimizations: int
    total_cutting_plans: int

