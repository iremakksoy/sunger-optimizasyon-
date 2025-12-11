"""
Kesim planı API endpoint'leri
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from database import Database

router = APIRouter(prefix="/cutting-plans", tags=["cutting-plans"])

@router.get("")
async def get_cutting_plans(session_id: Optional[int] = None):
    """Kesim planlarını getir"""
    try:
        if session_id:
            query = """
                SELECT 
                    cp.*,
                    json_agg(
                        json_build_object(
                            'id', cpi.id,
                            'order_item_id', cpi.order_item_id,
                            'position_x', cpi.position_x,
                            'position_y', cpi.position_y,
                            'position_z', cpi.position_z,
                            'cut_width', cpi.cut_width,
                            'cut_length', cpi.cut_length,
                            'cut_height', cpi.cut_height,
                            'cut_quantity', cpi.cut_quantity,
                            'rotation', cpi.rotation
                        )
                    ) as items
                FROM cutting_plans cp
                LEFT JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
                WHERE cp.optimization_session_id = %s
                GROUP BY cp.id
                ORDER BY cp.plan_no
            """
            plans = Database.execute_query(query, (session_id,))
        else:
            query = """
                SELECT 
                    cp.id, cp.optimization_session_id, cp.plan_no, cp.source_product_id, cp.source_stock_id,
                    cp.source_width, cp.source_length, cp.source_height,
                    cp.waste_percentage, cp.waste_area, cp.total_area, cp.used_area,
                    cp.waste_volume, cp.total_volume, cp.used_volume,
                    cp.status, cp.created_at, cp.updated_at,
                    json_agg(
                        json_build_object(
                            'id', cpi.id,
                            'order_item_id', cpi.order_item_id,
                            'position_x', cpi.position_x,
                            'position_y', cpi.position_y,
                            'position_z', COALESCE(cpi.position_z, 0),
                            'cut_width', cpi.cut_width,
                            'cut_length', cpi.cut_length,
                            'cut_height', COALESCE(cpi.cut_height, 0),
                            'cut_quantity', cpi.cut_quantity,
                            'rotation', cpi.rotation
                        )
                    ) FILTER (WHERE cpi.id IS NOT NULL) as items
                FROM cutting_plans cp
                LEFT JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
                GROUP BY cp.id, cp.optimization_session_id, cp.plan_no, cp.source_product_id, cp.source_stock_id,
                         cp.source_width, cp.source_length, cp.source_height,
                         cp.waste_percentage, cp.waste_area, cp.total_area, cp.used_area,
                         cp.waste_volume, cp.total_volume, cp.used_volume,
                         cp.status, cp.created_at, cp.updated_at
                ORDER BY cp.created_at DESC
                LIMIT 50
            """
            plans = Database.execute_query(query)
        
        return [dict(p) for p in plans]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{plan_id}")
async def get_cutting_plan(plan_id: int):
    """Kesim planı detayını getir"""
    try:
        query = """
            SELECT 
                cp.*,
                os.session_name,
                json_agg(
                    json_build_object(
                        'id', cpi.id,
                        'order_item_id', cpi.order_item_id,
                        'position_x', cpi.position_x,
                        'position_y', cpi.position_y,
                        'cut_width', cpi.cut_width,
                        'cut_length', cpi.cut_length,
                        'cut_quantity', cpi.cut_quantity,
                        'rotation', cpi.rotation,
                        'product_name', oi.product_name,
                        'stock_code', p.stock_code
                    )
                ) as items
            FROM cutting_plans cp
            INNER JOIN optimization_sessions os ON cp.optimization_session_id = os.id
            LEFT JOIN cutting_plan_items cpi ON cp.id = cpi.cutting_plan_id
            LEFT JOIN order_items oi ON cpi.order_item_id = oi.id
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE cp.id = %s
            GROUP BY cp.id, os.session_name
        """
        plan = Database.execute_one(query, (plan_id,))
        if not plan:
            raise HTTPException(status_code=404, detail="Kesim planı bulunamadı")
        return dict(plan)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

