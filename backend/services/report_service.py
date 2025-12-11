"""
Rapor servisleri
"""
from database import Database
from typing import Dict

class ReportService:
    @staticmethod
    def create_report(session_id: int):
        """Optimizasyon raporu oluştur"""
        try:
            # Session bilgilerini al
            session = Database.execute_one(
                "SELECT order_ids FROM optimization_sessions WHERE id = %s",
                (session_id,)
            )
            
            if not session:
                return
            
            # İstatistikleri hesapla
            stats_query = """
                SELECT 
                    COUNT(DISTINCT o.id) as total_orders,
                    COUNT(oi.id) as total_order_items,
                    SUM(oi.quantity) as total_quantity_ordered,
                    COUNT(DISTINCT cp.id) as total_cutting_plans,
                    AVG(cp.waste_percentage) as avg_waste_percentage,
                    SUM(cp.waste_area) as total_waste_area,
                    SUM(cp.total_area) as total_area,
                    SUM(cp.used_area) as total_used_area
                FROM optimization_sessions os
                JOIN orders o ON o.id = ANY(os.order_ids)
                LEFT JOIN order_items oi ON o.id = oi.order_id
                LEFT JOIN cutting_plans cp ON os.id = cp.optimization_session_id
                WHERE os.id = %s
            """
            
            stats = Database.execute_one(stats_query, (session_id,))
            
            # Rapor verisini hazırla
            report_data = {
                'summary': {
                    'total_orders': stats.get('total_orders', 0) or 0,
                    'total_order_items': stats.get('total_order_items', 0) or 0,
                    'total_quantity_ordered': stats.get('total_quantity_ordered', 0) or 0,
                    'total_cutting_plans': stats.get('total_cutting_plans', 0) or 0,
                    'avg_waste_percentage': float(stats.get('avg_waste_percentage', 0) or 0),
                    'total_waste_area': float(stats.get('total_waste_area', 0) or 0),
                    'total_area': float(stats.get('total_area', 0) or 0),
                    'total_used_area': float(stats.get('total_used_area', 0) or 0),
                },
                'timestamp': str(Database.execute_one("SELECT CURRENT_TIMESTAMP as ts")['ts'])
            }
            
            # Raporu kaydet
            import json
            query = """
                INSERT INTO optimization_reports (
                    optimization_session_id,
                    total_orders,
                    total_order_items,
                    total_quantity_ordered,
                    total_quantity_deliverable,
                    total_cutting_plans,
                    total_waste_percentage,
                    total_waste_area,
                    total_area,
                    report_data
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """
            
            Database.execute_query(query, (
                session_id,
                stats.get('total_orders', 0) or 0,
                stats.get('total_order_items', 0) or 0,
                stats.get('total_quantity_ordered', 0) or 0,
                stats.get('total_quantity_ordered', 0) or 0,  # deliverable = ordered for now
                stats.get('total_cutting_plans', 0) or 0,
                float(stats.get('avg_waste_percentage', 0) or 0),
                float(stats.get('total_waste_area', 0) or 0),
                float(stats.get('total_area', 0) or 0),
                json.dumps(report_data)
            ), fetch=False)
            
        except Exception as e:
            print(f"Rapor oluşturma hatası: {e}")
            import traceback
            traceback.print_exc()

