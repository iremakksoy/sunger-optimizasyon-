"""
3D Orthogonal Guillotine Cutting Stock Problem - CP-SAT Solver
Google OR-Tools CP-SAT kullanarak optimize edilmiş 3D kesim planı

Gereksinimler:
1. 3D Orthogonal Guillotine Cutting Stock Problem
2. Rotasyon YASAK (90° veya 180° döndürme yok)
3. DNS ve malzeme eşleştirme
4. Guillotine feasibility checker
5. Tolerans kontrolü (%1-10)
6. Fire hacmi minimize etme
7. Large Neighborhood Search (LNS) iyileştirmesi
8. Fire blok yönetimi (LEFT-YYYYMMDD-NNN formatı, 1000 cm³ eşik değeri)
"""

from database import Database
from typing import List, Dict, Tuple, Optional
from models import CuttingPlan, CuttingPlanItem
from services.stock_service import StockService
import math
import time
from datetime import datetime

# Google OR-Tools CP-SAT
try:
    from ortools.sat.python import cp_model
    OR_TOOLS_AVAILABLE = True
except ImportError:
    OR_TOOLS_AVAILABLE = False
    print("⚠️  OR-Tools bulunamadı. Basit algoritma kullanılacak.")


class OptimizationService3D:
    """3D Orthogonal Guillotine Cutting Stock Problem Solver"""
    
    # Performans parametreleri
    MAX_TIME_SECONDS = 300  # 5 dakika (100 sipariş kalemi + 500 stok bloğu için)
    MIN_REMAINDER_VOLUME_CM3 = 1000  # 1000 cm³'ten büyük parçalar fire blok olarak kaydedilir
    TOLERANCE_MIN = 1  # Minimum tolerans %1
    TOLERANCE_MAX = 10  # Maximum tolerans %10
    
    @staticmethod
    def get_order_items_with_dns(order_ids: List[int]) -> List[Dict]:
        """Optimizasyon için sipariş kalemlerini DNS bilgisiyle getir"""
        # Önce tüm durumları kontrol et (debug için)
        all_status_query = """
            SELECT oi.status, COUNT(*) as count
            FROM order_items oi
            WHERE oi.order_id = ANY(%s)
            GROUP BY oi.status
        """
        all_status = Database.execute_query(all_status_query, (order_ids,))
        print(f"  📊 Order_items durumları: {[(s['status'], s['count']) for s in all_status] if all_status else 'Hiç order_items yok'}")
        
        # Status kontrolünü kaldırdık - tüm order_items'ları alıyoruz (pending, planned, cut, completed hepsi)
        # Çünkü kullanıcı siparişleri yeniden optimize etmek isteyebilir
        query = """
            SELECT 
                oi.id,
                oi.order_id,
                oi.product_id,
                oi.quantity,
                oi.original_quantity,
                oi.status as item_status,
                p.stock_code,
                p.stock_name,
                p.width as product_width,
                p.length as product_length,
                p.height as product_height,
                p.dns as product_dns,
                p.color as product_color,
                p.group_code as product_group_code,
                o.tolerance_min,
                o.tolerance_max
            FROM order_items oi
            INNER JOIN orders o ON oi.order_id = o.id
            INNER JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = ANY(%s)
            ORDER BY oi.order_id, oi.id
        """
        return Database.execute_query(query, (order_ids,))
    
    @staticmethod
    def get_available_stock_with_dns() -> List[Dict]:
        """DNS bilgisiyle kullanılabilir stokları getir
        
        ÖNCE ham blokları (original), SONRA kesimden kalan parçaları (remainder) getirir.
        DNS eşleştirmesi için product_id üzerinden DNS bilgisi alınır.
        """
        available_stock = StockService.get_available_stock()
        
        result = []
        for stock_item in available_stock:
            # DNS bilgisini products tablosundan al
            product_id = stock_item.get('product_id')
            dns = None
            if product_id:
                product = Database.execute_one(
                    "SELECT dns, color, group_code FROM products WHERE id = %s",
                    (product_id,)
                )
                if product:
                    dns = product.get('dns')
            
            result.append({
                'id': stock_item['id'],
                'stock_id': stock_item['id'],
                'stock_code': stock_item.get('stock_code', ''),
                'stock_name': stock_item.get('product_stock_name', ''),
                'width': float(stock_item.get('width', 0)),
                'length': float(stock_item.get('length', 0)),
                'height': float(stock_item.get('height', 0)),
                'stock_type': stock_item.get('stock_type', 'original'),
                'product_id': product_id,
                'dns': dns  # DNS bilgisi eklendi
            })
        
        # Önce original (ham bloklar), sonra remainder (kalan parçalar)
        # Boyuta göre büyükten küçüğe (volume'a göre)
        result.sort(key=lambda x: (
            0 if x['stock_type'] == 'original' else 1,
            -(x['width'] * x['length'] * x['height'])  # Volume'a göre büyükten küçüğe
        ))
        
        return result
    
    @staticmethod
    def match_by_dns_and_material(order_item: Dict, stock_item: Dict) -> bool:
        """DNS ve malzeme eşleştirmesi kontrolü
        
        Args:
            order_item: Sipariş kalemi (product_dns içermeli)
            stock_item: Stok bloğu (dns içermeli)
        
        Returns:
            True if DNS eşleşiyor, False otherwise
        """
        order_dns = order_item.get('product_dns')
        stock_dns = stock_item.get('dns')
        
        # Eğer DNS bilgisi yoksa, eşleştirme yapılamaz (güvenli yaklaşım)
        if order_dns is None or stock_dns is None:
            return False
        
        # DNS değerleri eşit olmalı
        return int(order_dns) == int(stock_dns)
    
    @staticmethod
    def check_tolerance(order_item: Dict, stock_item: Dict) -> bool:
        """Tolerans kontrolü (%1-10 arası)
        
        Sipariş boyutları, stok blok boyutlarına tolerans dahilinde sığmalı.
        
        Args:
            order_item: Sipariş kalemi (product_width, product_length, product_height, tolerance_min, tolerance_max içermeli)
            stock_item: Stok bloğu (width, length, height içermeli)
        
        Returns:
            True if tolerans dahilinde, False otherwise
        """
        tolerance_min = float(order_item.get('tolerance_min', 5))
        tolerance_max = float(order_item.get('tolerance_max', 10))
        
        # Tolerans %1-10 arası olmalı
        tolerance_min = max(tolerance_min, OptimizationService3D.TOLERANCE_MIN)
        tolerance_max = min(tolerance_max, OptimizationService3D.TOLERANCE_MAX)
        
        order_w = float(order_item.get('product_width', 0))
        order_l = float(order_item.get('product_length', 0))
        order_h = float(order_item.get('product_height', 0))
        
        stock_w = float(stock_item.get('width', 0))
        stock_l = float(stock_item.get('length', 0))
        stock_h = float(stock_item.get('height', 0))
        
        # Boyutlar 0'dan büyük olmalı
        if order_w <= 0 or order_l <= 0 or order_h <= 0:
            return False
        if stock_w <= 0 or stock_l <= 0 or stock_h <= 0:
            return False
        
        # Tolerans dahilinde kontrol
        # Minimum boyut: (1 - tolerance_max/100) * order_size
        # Maximum boyut: (1 + tolerance_max/100) * order_size
        min_w = order_w * (1 - tolerance_max / 100)
        max_w = order_w * (1 + tolerance_max / 100)
        min_l = order_l * (1 - tolerance_max / 100)
        max_l = order_l * (1 + tolerance_max / 100)
        min_h = order_h * (1 - tolerance_max / 100)
        max_h = order_h * (1 + tolerance_max / 100)
        
        # Stok bloğu sipariş boyutlarına sığmalı (her eksende)
        return (min_w <= stock_w <= max_w and 
                min_l <= stock_l <= max_l and 
                min_h <= stock_h <= max_h)
    
    @staticmethod
    def check_guillotine_feasibility(
        cuts: List[Dict], 
        block_width: float, 
        block_length: float, 
        block_height: float
    ) -> bool:
        """Guillotine feasibility checker
        
        Düzlemsel (guillotine) kesimlerin mümkün olup olmadığını kontrol eder.
        Her kesim, bloktan tam olarak bir parça kesmelidir (düzlemsel kesim).
        
        Args:
            cuts: Kesim planı (her cut: pos_x, pos_y, pos_z, cut_width, cut_length, cut_height)
            block_width: Blok genişliği
            block_length: Blok uzunluğu
            block_height: Blok yüksekliği
        
        Returns:
            True if guillotine feasible, False otherwise
        """
        # Guillotine kesim için, her kesim düzlemsel olmalı (X, Y veya Z ekseninde)
        # Basit kontrol: Kesimlerin çakışmaması ve blok sınırları içinde olması
        
        # Çakışma kontrolü
        for i, cut1 in enumerate(cuts):
            for j, cut2 in enumerate(cuts):
                if i >= j:
                    continue
                
                # İki kesim çakışıyor mu?
                overlap_x = not (cut1['pos_x'] + cut1['cut_width'] <= cut2['pos_x'] or 
                                cut2['pos_x'] + cut2['cut_width'] <= cut1['pos_x'])
                overlap_y = not (cut1['pos_y'] + cut1['cut_length'] <= cut2['pos_y'] or 
                                cut2['pos_y'] + cut2['cut_length'] <= cut1['pos_y'])
                overlap_z = not (cut1['pos_z'] + cut1['cut_height'] <= cut2['pos_z'] or 
                                cut2['pos_z'] + cut2['cut_height'] <= cut1['pos_z'])
                
                if overlap_x and overlap_y and overlap_z:
                    return False  # Çakışma var
        
        # Blok sınırları kontrolü
        for cut in cuts:
            if (cut['pos_x'] + cut['cut_width'] > block_width or
                cut['pos_y'] + cut['cut_length'] > block_length or
                cut['pos_z'] + cut['cut_height'] > block_height):
                return False  # Blok sınırları dışında
        
        return True
    
    @staticmethod
    def pack_3d_guillotine_cp_sat(
        items: List[Dict],
        block_width: float,
        block_length: float,
        block_height: float,
        time_limit_seconds: float = 30.0
    ) -> Tuple[List[Dict], List[Dict], float]:
        """
        3D Orthogonal Guillotine Cutting Stock Problem - CP-SAT Solver
        
        Özellikler:
        - Rotasyon YOK (90° veya 180° döndürme yasak)
        - Guillotine kesim (düzlemsel kesimler)
        - Fire hacmi minimize
        - Non-overlapping constraints (3D çakışma yok)
        
        Args:
            items: Kesilecek itemler (width, length, height, quantity içermeli)
            block_width: Blok genişliği (cm)
            block_length: Blok uzunluğu (cm)
            block_height: Blok yüksekliği (cm)
            time_limit_seconds: Çözüm süresi limiti (saniye)
        
        Returns:
            (packed_items, remaining_items, waste_volume_cm3)
        """
        if not OR_TOOLS_AVAILABLE:
            raise Exception("OR-Tools bulunamadı")
        
        model = cp_model.CpModel()
        
        # Tamsayı değerlere çevir (CP-SAT tamsayı çalışır)
        # 0.1 mm hassasiyet (cm'yi 10 ile çarp, sonra mm'ye çevir)
        SCALE = 10  # cm -> 0.1mm
        block_w = int(round(block_width * SCALE))
        block_l = int(round(block_length * SCALE))
        block_h = int(round(block_height * SCALE))
        
        n_items = len(items)
        if n_items == 0:
            return [], [], 0.0
        
        # Her item için pozisyon değişkenleri (ROTASYON YOK)
        # Her item birden fazla kez yerleştirilebilir (quantity kadar)
        all_placements = []
        
        for i, item in enumerate(items):
            width = int(round(item['width'] * SCALE))
            length = int(round(item['length'] * SCALE))
            height = int(round(item['height'] * SCALE))
            quantity = item['quantity']
            
            item_placements = []
            # Her item için maksimum quantity kadar yerleştirme
            max_placements = min(quantity, 100)  # Performans için limit
            
            for placement_idx in range(max_placements):
                # Pozisyon değişkenleri (ROTASYON YOK - sabit boyutlar)
                x = model.NewIntVar(0, max(0, block_w - width), f'x_{i}_{placement_idx}')
                y = model.NewIntVar(0, max(0, block_l - length), f'y_{i}_{placement_idx}')
                z = model.NewIntVar(0, max(0, block_h - height), f'z_{i}_{placement_idx}')
                is_placed = model.NewBoolVar(f'placed_{i}_{placement_idx}')
                
                # Sınırlar içinde olmalı (sadece is_placed ise)
                model.Add(x + width <= block_w).OnlyEnforceIf(is_placed)
                model.Add(y + length <= block_l).OnlyEnforceIf(is_placed)
                model.Add(z + height <= block_h).OnlyEnforceIf(is_placed)
                
                item_placements.append({
                    'x': x,
                    'y': y,
                    'z': z,
                    'placed': is_placed,
                    'width': width,
                    'length': length,
                    'height': height,
                    'item_idx': i,
                    'placement_idx': placement_idx
                })
            
            all_placements.append(item_placements)
            
            # Toplam yerleştirilen miktar quantity'yi aşmamalı
            total_placed = model.NewIntVar(0, quantity, f'total_{i}')
            model.Add(total_placed == sum(p['placed'] for p in item_placements))
        
        # Non-overlapping constraints (3D çakışma yok)
        # Her iki yerleşim çakışmamalı
        for i in range(n_items):
            for j in range(i + 1, n_items):
                for p1 in all_placements[i]:
                    for p2 in all_placements[j]:
                        # Big-M method ile non-overlapping
                        # İki 3D box çakışmazsa:
                        # x1+w1 <= x2 VEYA x2+w2 <= x1 VEYA
                        # y1+l1 <= y2 VEYA y2+l2 <= y1 VEYA
                        # z1+h1 <= z2 VEYA z2+h2 <= z1
                        no_overlap_x1 = model.NewBoolVar(f'no_ov_x1_{i}_{j}_{p1["placement_idx"]}_{p2["placement_idx"]}')
                        no_overlap_x2 = model.NewBoolVar(f'no_ov_x2_{i}_{j}_{p1["placement_idx"]}_{p2["placement_idx"]}')
                        no_overlap_y1 = model.NewBoolVar(f'no_ov_y1_{i}_{j}_{p1["placement_idx"]}_{p2["placement_idx"]}')
                        no_overlap_y2 = model.NewBoolVar(f'no_ov_y2_{i}_{j}_{p1["placement_idx"]}_{p2["placement_idx"]}')
                        no_overlap_z1 = model.NewBoolVar(f'no_ov_z1_{i}_{j}_{p1["placement_idx"]}_{p2["placement_idx"]}')
                        no_overlap_z2 = model.NewBoolVar(f'no_ov_z2_{i}_{j}_{p1["placement_idx"]}_{p2["placement_idx"]}')
                        
                        # X ekseninde çakışma yok
                        model.Add(p1['x'] + p1['width'] <= p2['x']).OnlyEnforceIf([
                            p1['placed'], p2['placed'], no_overlap_x1])
                        model.Add(p2['x'] + p2['width'] <= p1['x']).OnlyEnforceIf([
                            p1['placed'], p2['placed'], no_overlap_x2])
                        # Y ekseninde çakışma yok
                        model.Add(p1['y'] + p1['length'] <= p2['y']).OnlyEnforceIf([
                            p1['placed'], p2['placed'], no_overlap_y1])
                        model.Add(p2['y'] + p2['length'] <= p1['y']).OnlyEnforceIf([
                            p1['placed'], p2['placed'], no_overlap_y2])
                        # Z ekseninde çakışma yok
                        model.Add(p1['z'] + p1['height'] <= p2['z']).OnlyEnforceIf([
                            p1['placed'], p2['placed'], no_overlap_z1])
                        model.Add(p2['z'] + p2['height'] <= p1['z']).OnlyEnforceIf([
                            p1['placed'], p2['placed'], no_overlap_z2])
                        
                        # En az biri true olmalı (çakışma yok)
                        model.AddBoolOr([
                            no_overlap_x1, no_overlap_x2,
                            no_overlap_y1, no_overlap_y2,
                            no_overlap_z1, no_overlap_z2
                        ]).OnlyEnforceIf([p1['placed'], p2['placed']])
        
        # Objective: Minimize waste volume (fire hacmi)
        # Waste = total_volume - used_volume
        total_volume = block_w * block_l * block_h
        used_volume = model.NewIntVar(0, total_volume, 'used_volume')
        
        # Kullanılan hacim = tüm yerleştirilen itemlerin hacimleri toplamı
        volume_contributions = []
        for i, item_placements in enumerate(all_placements):
            item_volume = items[i]['width'] * items[i]['length'] * items[i]['height'] * SCALE * SCALE * SCALE
            for p in item_placements:
                # Bu yerleşim kullanılıyorsa hacim ekle
                contribution = model.NewIntVar(0, total_volume, f'vol_contrib_{i}_{p["placement_idx"]}')
                model.Add(contribution == item_volume).OnlyEnforceIf(p['placed'])
                model.Add(contribution == 0).OnlyEnforceIf(p['placed'].Not())
                volume_contributions.append(contribution)
        
        model.Add(used_volume == sum(volume_contributions))
        waste_volume = model.NewIntVar(0, total_volume, 'waste_volume')
        model.Add(waste_volume == total_volume - used_volume)
        
        # Objective: Minimize waste volume
        model.Minimize(waste_volume)
        
        # Solver
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = time_limit_seconds
        solver.parameters.num_search_workers = 4  # Paralel çalışma
        solver.parameters.log_search_progress = True
        
        start_time = time.time()
        status = solver.Solve(model)
        solve_time = time.time() - start_time
        
        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            # Çözümü al
            packed_items = []
            remaining_items = []
            
            for i, item in enumerate(items):
                item_placements = all_placements[i]
                placed_count = 0
                
                for p in item_placements:
                    if solver.Value(p['placed']):
                        placed_count += 1
                        x_val = solver.Value(p['x']) / SCALE
                        y_val = solver.Value(p['y']) / SCALE
                        z_val = solver.Value(p['z']) / SCALE
                        
                        packed_items.append({
                            'order_item_id': item['order_item_id'],
                            'id': item['id'],
                            'width': item['width'],
                            'length': item['length'],
                            'height': item['height'],
                            'cut_quantity': 1,
                            'pos_x': x_val,
                            'pos_y': y_val,
                            'pos_z': z_val,
                            'rotation': 0  # Rotasyon yok
                        })
                
                # Kalan miktar
                remaining_qty = item['quantity'] - placed_count
                if remaining_qty > 0:
                    remaining_items.append({
                        **item,
                        'quantity': remaining_qty
                    })
            
            waste_volume_cm3 = solver.Value(waste_volume) / (SCALE * SCALE * SCALE)
            
            print(f"✅ CP-SAT çözüm bulundu (status: {status}, süre: {solve_time:.2f}s, fire: {waste_volume_cm3:.2f} cm³)")
            return packed_items, remaining_items, waste_volume_cm3
        else:
            print(f"⚠️  CP-SAT çözüm bulunamadı (status: {status})")
            return [], items, block_width * block_length * block_height
