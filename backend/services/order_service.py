"""
Sipariş işlem servisleri
"""
from database import Database
from typing import List, Dict, Optional
from datetime import datetime

class OrderService:
    @staticmethod
    def get_all_orders(search: Optional[str] = None, limit: int = 100, offset: int = 0):
        """Tüm siparişleri getir"""
        query = """
            SELECT 
                o.id,
                o.order_ref_code,
                o.order_date,
                o.delivery_date,
                o.order_no,
                o.status,
                o.tolerance_min,
                o.tolerance_max,
                c.customer_name,
                COUNT(oi.id) as item_count
            FROM orders o
            INNER JOIN customers c ON o.customer_id = c.id
            LEFT JOIN order_items oi ON o.id = oi.order_id
        """
        params = []
        
        if search:
            query += " WHERE o.order_no ILIKE %s OR c.customer_name ILIKE %s"
            params.extend([f"%{search}%", f"%{search}%"])
        
        query += " GROUP BY o.id, o.order_ref_code, o.order_date, o.delivery_date, o.order_no, o.status, o.tolerance_min, o.tolerance_max, c.customer_name"
        query += " ORDER BY o.order_date DESC, o.id DESC"
        query += " LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        return Database.execute_query(query, params if params else None)
    
    @staticmethod
    def get_order_by_id(order_id: int):
        """Sipariş detayını getir"""
        query = """
            SELECT 
                o.*,
                c.customer_code,
                c.customer_name,
                json_agg(
                    json_build_object(
                        'id', oi.id,
                        'product_id', oi.product_id,
                        'product_name', oi.product_name,
                        'quantity', oi.quantity,
                        'original_quantity', oi.original_quantity,
                        'status', oi.status,
                        'stock_code', p.stock_code,
                        'stock_name', p.stock_name
                    )
                ) as items
            FROM orders o
            INNER JOIN customers c ON o.customer_id = c.id
            LEFT JOIN order_items oi ON o.id = oi.order_id
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE o.id = %s
            GROUP BY o.id, c.id
        """
        return Database.execute_one(query, (order_id,))
    
    @staticmethod
    def create_order_from_excel(data: Dict):
        """Excel'den sipariş oluştur"""
        # Bu fonksiyon excel_loader.py'deki mantıkla entegre edilecek
        pass

