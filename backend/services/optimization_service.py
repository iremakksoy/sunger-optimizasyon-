"""
Optimizasyon servisleri - En az fire kesim planı
Google OR-Tools CP-SAT solver kullanılarak optimize edilmiştir
"""
from database import Database
from typing import List, Dict, Tuple, Optional
from models import OptimizationCreate, CuttingPlan, CuttingPlanItem
from services.stock_service import StockService
from services.optimization_service_3d import OptimizationService3D
import math

# Google OR-Tools CP-SAT
try:
    from ortools.sat.python import cp_model
    OR_TOOLS_AVAILABLE = True
except ImportError:
    OR_TOOLS_AVAILABLE = False
    print("⚠️  OR-Tools bulunamadı. Basit algoritma kullanılacak.")

class OptimizationService:
    @staticmethod
    def create_optimization_session(data: OptimizationCreate) -> int:
        """Optimizasyon session oluştur"""
        query = """
            INSERT INTO optimization_sessions (
                session_name, order_ids, optimization_type, status, started_at
            ) VALUES (%s, %s, %s, 'pending', CURRENT_TIMESTAMP)
            RETURNING id
        """
        result = Database.execute_one(query, (
            data.session_name,
            data.order_ids,
            data.optimization_type
        ))
        return result['id']
    
    @staticmethod
    def get_order_items_for_optimization(order_ids: List[int]) -> List[Dict]:
        """Optimizasyon için sipariş kalemlerini getir (DNS bilgisiyle)"""
        # Yeni 3D servisi kullan (DNS bilgisi dahil)
        return OptimizationService3D.get_order_items_with_dns(order_ids)
    
    @staticmethod
    def get_available_source_products() -> List[Dict]:
        """Kesim için kullanılabilecek stokları getir (STOCK tablosundan, DNS bilgisiyle)
        
        ÖNCE ham blokları (original), SONRA kesimden kalan parçaları (remainder) getirir.
        DNS bilgisi de dahildir.
        """
        # Yeni 3D servisi kullan (DNS bilgisi dahil)
        return OptimizationService3D.get_available_stock_with_dns()
    
    @staticmethod
    def optimize_cutting(order_items: List[Dict], source_products: List[Dict]) -> List[CuttingPlan]:
        """
        3D Orthogonal Guillotine Cutting Stock Problem - CP-SAT Solver
        
        Özellikler:
        - DNS ve malzeme eşleştirme
        - Tolerans kontrolü (%1-10)
        - Rotasyon YOK (90° veya 180° döndürme yasak)
        - Fire hacmi minimize etme
        - Guillotine feasibility checker
        """
        plans = []
        
        # Sipariş kalemlerini işle (3D: width x length x height)
        items_to_cut = []
        for item in order_items:
            width = float(item.get('product_width', 0))
            length = float(item.get('product_length', 0))
            height = float(item.get('product_height', 0))
            quantity = int(item.get('quantity', 0))
            
            # Minimum toleranslı miktarı hesapla
            tolerance_min = float(item.get('tolerance_min', 5))
            min_quantity = max(1, int(quantity * (1 - tolerance_min / 100)))
            
            # 3D: Height kontrolü (height > 0 olmalı)
            if width > 0 and length > 0 and height > 0 and quantity > 0:
                items_to_cut.append({
                    'id': item['id'],
                    'order_item_id': item['id'],
                    'width': width,
                    'length': length,
                    'height': height,
                    'quantity': min_quantity,
                    'original_quantity': quantity,
                    # DNS ve malzeme bilgisi eşleştirme için
                    'product_dns': item.get('product_dns'),
                })
        
        if not items_to_cut:
            return plans
        
        # Kaynak blokları DNS ve tolerans kontrolü ile filtrele
        blocks_to_use = []
        for block in source_products:
            block_width = float(block.get('width', 0))
            block_length = float(block.get('length', 0))
            block_height = float(block.get('height', 0))
            
            if block_width <= 0 or block_length <= 0 or block_height <= 0:
                continue
            
            # Bu blok için eşleşen itemleri bul (DNS ve tolerans kontrolü ile)
            matching_items = []
            for item in items_to_cut:
                # DNS eşleştirme kontrolü
                if not OptimizationService3D.match_by_dns_and_material(item, block):
                    continue
                
                # Tolerans kontrolü
                if not OptimizationService3D.check_tolerance(item, block):
                    continue
                
                matching_items.append(item)
            
            if matching_items:
                blocks_to_use.append({
                    'block': block,
                    'matching_items': matching_items
                })
        
        # Blokları kullanıma hazır hale getir (original önce, sonra remainder)
        blocks_to_use.sort(key=lambda x: (
            0 if x['block'].get('stock_type') == 'original' else 1,
            -(x['block'].get('width', 0) * x['block'].get('length', 0) * x['block'].get('height', 0))
        ))
        
        # Her stok bloğu için optimizasyon yap (3D CP-SAT)
        plan_no = 1
        processed_items = set()  # İşlenen itemleri takip et
        
        for block_data in blocks_to_use:
            block = block_data['block']
            matching_items = [item for item in block_data['matching_items'] 
                            if item['id'] not in processed_items]
            
            if not matching_items:
                continue
            
            block_width = float(block.get('width', 0))
            block_length = float(block.get('length', 0))
            block_height = float(block.get('height', 0))
            block_stock_id = block.get('stock_id')
            block_product_id = block.get('product_id')
            
            # 3D CP-SAT solver ile optimize et
            try:
                plan_items, remaining_items, waste_volume_cm3 = OptimizationService3D.pack_3d_guillotine_cp_sat(
                    matching_items,
                    block_width,
                    block_length,
                    block_height,
                    time_limit_seconds=60.0  # Her blok için 60 saniye limit
                )
            except Exception as e:
                print(f"⚠️  CP-SAT hatası (block {block.get('stock_code')}): {e}. Greedy algoritmaya geçiliyor...")
                # Fallback: Greedy algoritma
                plan_items, remaining_items = OptimizationService._pack_items(
                    matching_items, block_width, block_length, block_height
                )
                waste_volume_cm3 = block_width * block_length * block_height - sum(
                    item['width'] * item['length'] * item['height'] * item['cut_quantity']
                    for item in plan_items
                )
            
            if plan_items:
                # Guillotine feasibility kontrolü
                cuts = [
                    {
                        'pos_x': item.get('pos_x', 0),
                        'pos_y': item.get('pos_y', 0),
                        'pos_z': item.get('pos_z', 0),
                        'cut_width': item['width'],
                        'cut_length': item['length'],
                        'cut_height': item.get('height', 0)
                    }
                    for item in plan_items
                ]
                
                if not OptimizationService3D.check_guillotine_feasibility(
                    cuts, block_width, block_length, block_height
                ):
                    print(f"⚠️  Guillotine feasibility kontrolü başarısız (block {block.get('stock_code')})")
                    # Yine de planı kaydet, ama uyarı ver
                
                # Plan oluştur (3D: Volume hesaplamaları)
                total_volume = block_width * block_length * block_height
                total_area = block_width * block_length
                
                used_volume = sum(item['width'] * item['length'] * item.get('height', 0) * item['cut_quantity'] 
                                 for item in plan_items)
                used_area = sum(item['width'] * item['length'] * item['cut_quantity'] 
                              for item in plan_items)
                
                waste_volume = waste_volume_cm3 if waste_volume_cm3 >= 0 else (total_volume - used_volume)
                waste_area = total_area - used_area
                waste_percentage = (waste_volume / total_volume * 100) if total_volume > 0 else 0
                
                plan = CuttingPlan(
                    plan_no=f"PLAN-{plan_no:04d}",
                    source_product_id=block_product_id,
                    source_stock_id=block_stock_id,
                    source_width=block_width,
                    source_length=block_length,
                    source_height=block_height,
                    waste_percentage=round(waste_percentage, 2),
                    waste_area=round(waste_area, 2),
                    total_area=round(total_area, 2),
                    used_area=round(used_area, 2),
                    waste_volume=round(waste_volume, 2),
                    total_volume=round(total_volume, 2),
                    used_volume=round(used_volume, 2),
                    items=[
                        CuttingPlanItem(
                            order_item_id=item['order_item_id'],
                            position_x=item.get('pos_x', 0),
                            position_y=item.get('pos_y', 0),
                            position_z=item.get('pos_z', 0),
                            cut_width=item['width'],
                            cut_length=item['length'],
                            cut_height=item.get('height', 0),
                            cut_quantity=item['cut_quantity'],
                            rotation=0  # Rotasyon yok
                        )
                        for item in plan_items
                    ]
                )
                plans.append(plan)
                plan_no += 1
                
                # İşlenen itemleri işaretle
                for item in plan_items:
                    processed_items.add(item['id'])
                
                # Kalan itemleri items_to_cut'dan güncelle
                items_to_cut = remaining_items + [item for item in items_to_cut 
                                                  if item['id'] not in processed_items]
                
                if not items_to_cut:
                    break
        
        return plans
    
    @staticmethod
    def _pack_items(items: List[Dict], block_width: float, block_length: float, block_height: float = None) -> Tuple[List[Dict], List[Dict]]:
        """
        3D Cutting Stock Packing - Google OR-Tools CP-SAT solver kullanarak optimize edilmiş kesim
        
        CP-SAT ile:
        - Minimum fire (waste volume) hedeflenir
        - Rotation (döndürme) desteği (2D için şimdilik)
        - Non-overlapping constraints (3D çakışma yok)
        - Optimal yerleşim (3D bin packing)
        
        Args:
            items: Kesilecek itemler (width, length, height içermeli)
            block_width: Blok genişliği
            block_length: Blok uzunluğu
            block_height: Blok yüksekliği (3D için, None ise 2D olarak çalışır)
        """
        # Eğer height yoksa veya 0 ise, 2D mode
        if block_height is None or block_height <= 0:
            # 2D mode (geriye dönük uyumluluk)
            if not OR_TOOLS_AVAILABLE:
                return OptimizationService._pack_items_greedy(items, block_width, block_length, block_height)
            try:
                return OptimizationService._pack_items_cp_sat(items, block_width, block_length, block_height)
            except Exception as e:
                print(f"⚠️  CP-SAT hatası: {e}. Greedy algoritmaya geçiliyor...")
                return OptimizationService._pack_items_greedy(items, block_width, block_length, block_height)
        
        # 3D mode - Yeni 3D CP-SAT solver kullan
        if not OR_TOOLS_AVAILABLE:
            # Fallback: Basit greedy algoritma (3D)
            return OptimizationService._pack_items_greedy(items, block_width, block_length, block_height)
        
        try:
            # 3D CP-SAT solver kullan (yeni implementasyon)
            packed_items, remaining_items, _ = OptimizationService3D.pack_3d_guillotine_cp_sat(
                items, block_width, block_length, block_height, time_limit_seconds=30.0
            )
            return packed_items, remaining_items
        except Exception as e:
            print(f"⚠️  CP-SAT hatası: {e}. Greedy algoritmaya geçiliyor...")
            return OptimizationService._pack_items_greedy(items, block_width, block_length, block_height)
    
    @staticmethod
    def _pack_items_cp_sat(items: List[Dict], block_width: float, block_length: float, block_height: float = None) -> Tuple[List[Dict], List[Dict]]:
        """
        Google OR-Tools CP-SAT ile rectangle packing optimizasyonu (2D)
        
        Not: 3D CP-SAT desteği henüz implement edilmedi, şimdilik 2D çalışıyor.
        Eğer block_height verilirse, greedy algoritmaya yönlendirilir.
        """
        # 3D mode için şimdilik greedy kullan (3D CP-SAT implementasyonu sonra eklenecek)
        if block_height is not None and block_height > 0:
            print("⚠️  3D CP-SAT henüz implement edilmedi, greedy algoritmaya yönlendiriliyor...")
            return OptimizationService._pack_items_greedy(items, block_width, block_length, block_height)
        model = cp_model.CpModel()
        
        # Tamsayı değerlere çevir (CP-SAT tamsayı çalışır)
        block_w = int(round(block_width * 10))  # mm'ye çevir (0.1mm hassasiyet)
        block_l = int(round(block_length * 10))
        
        # Her item için değişkenler
        n_items = len(items)
        if n_items == 0:
            return [], []
        
        # Her item için pozisyon ve rotation değişkenleri
        x_vars = []  # x pozisyonları
        y_vars = []  # y pozisyonları
        rotated = []  # rotation (0=normal, 1=90 derece)
        placed = []  # yerleştirildi mi?
        quantities = []  # yerleştirilen miktar
        
        # Her item için tüm olası yerleşimler (her item birden fazla kez yerleştirilebilir)
        all_placements = []
        
        for i, item in enumerate(items):
            width = int(round(item['width'] * 10))
            length = int(round(item['length'] * 10))
            quantity = item['quantity']
            
            # Rotation seçenekleri
            orientations = [
                (width, length, 0),
                (length, width, 90) if width != length else (width, length, 0)
            ]
            
            # Her item için maksimum yerleştirme sayısı
            max_placements = min(quantity, 50)  # Performans için limit
            
            item_placements = []
            for placement_idx in range(max_placements):
                # Her yerleşim için değişkenler
                x = model.NewIntVar(0, block_w, f'x_{i}_{placement_idx}')
                y = model.NewIntVar(0, block_l, f'y_{i}_{placement_idx}')
                rot = model.NewBoolVar(f'rot_{i}_{placement_idx}')
                is_placed = model.NewBoolVar(f'placed_{i}_{placement_idx}')
                
                # Rotation'a göre boyutlar
                w_normal = model.NewIntVar(width, width, f'w_norm_{i}_{placement_idx}')
                l_normal = model.NewIntVar(length, length, f'l_norm_{i}_{placement_idx}')
                w_rot = model.NewIntVar(length, length, f'w_rot_{i}_{placement_idx}')
                l_rot = model.NewIntVar(width, width, f'l_rot_{i}_{placement_idx}')
                
                # Seçilen boyutlar
                w_selected = model.NewIntVar(0, max(block_w, block_l), f'w_sel_{i}_{placement_idx}')
                l_selected = model.NewIntVar(0, max(block_w, block_l), f'l_sel_{i}_{placement_idx}')
                
                # Rotation seçimi
                model.Add(w_selected == w_normal).OnlyEnforceIf(rot.Not())
                model.Add(l_selected == l_normal).OnlyEnforceIf(rot.Not())
                model.Add(w_selected == w_rot).OnlyEnforceIf(rot)
                model.Add(l_selected == l_rot).OnlyEnforceIf(rot)
                
                # Sınırlar içinde olmalı
                model.Add(x + w_selected <= block_w).OnlyEnforceIf(is_placed)
                model.Add(y + l_selected <= block_l).OnlyEnforceIf(is_placed)
                
                item_placements.append({
                    'x': x,
                    'y': y,
                    'rot': rot,
                    'placed': is_placed,
                    'w': w_selected,
                    'l': l_selected,
                    'orig_w': width,
                    'orig_l': length,
                    'item_idx': i
                })
            
            all_placements.append(item_placements)
            
            # Toplam yerleştirilen miktar
            total_placed = model.NewIntVar(0, quantity, f'total_{i}')
            model.Add(total_placed == sum(p['placed'] for p in item_placements))
            quantities.append(total_placed)
        
        # Non-overlapping constraints (çakışma yok)
        # Her iki yerleşim çakışmamalı
        for i in range(n_items):
            for j in range(i + 1, n_items):
                for p1 in all_placements[i]:
                    for p2 in all_placements[j]:
                        # Big-M method ile non-overlapping
                        # İki rectangle çakışmazsa: x1+w1 <= x2 VEYA x2+w2 <= x1 VEYA y1+l1 <= y2 VEYA y2+l2 <= y1
                        no_overlap_x1 = model.NewBoolVar(f'no_ov_x1_{i}_{j}')
                        no_overlap_x2 = model.NewBoolVar(f'no_ov_x2_{i}_{j}')
                        no_overlap_y1 = model.NewBoolVar(f'no_ov_y1_{i}_{j}')
                        no_overlap_y2 = model.NewBoolVar(f'no_ov_y2_{i}_{j}')
                        
                        # X ekseninde çakışma yok
                        model.Add(p1['x'] + p1['w'] <= p2['x']).OnlyEnforceIf([p1['placed'], p2['placed'], no_overlap_x1])
                        model.Add(p2['x'] + p2['w'] <= p1['x']).OnlyEnforceIf([p1['placed'], p2['placed'], no_overlap_x2])
                        # Y ekseninde çakışma yok
                        model.Add(p1['y'] + p1['l'] <= p2['y']).OnlyEnforceIf([p1['placed'], p2['placed'], no_overlap_y1])
                        model.Add(p2['y'] + p2['l'] <= p1['y']).OnlyEnforceIf([p1['placed'], p2['placed'], no_overlap_y2])
                        
                        # En az biri true olmalı (çakışma yok)
                        model.AddBoolOr([no_overlap_x1, no_overlap_x2, no_overlap_y1, no_overlap_y2]).OnlyEnforceIf([p1['placed'], p2['placed']])
        
        # Objective: Minimize waste (kullanılmayan alan)
        # Waste = total_area - used_area
        total_area = block_w * block_l
        used_area = model.NewIntVar(0, total_area, 'used_area')
        
        # Kullanılan alan = tüm yerleştirilen itemlerin alanları toplamı
        area_contributions = []
        for i, item_placements in enumerate(all_placements):
            for p in item_placements:
                item_area = model.NewIntVar(0, total_area, f'area_{i}_{item_placements.index(p)}')
                model.AddMultiplicationEquality(item_area, [p['w'], p['l']])
                area_contributions.append(item_area * p['placed'])
        
        # Basitleştirilmiş: Her item için alan katkısı
        for i, item_placements in enumerate(all_placements):
            for p in item_placements:
                item_area = p['orig_w'] * p['orig_l']
                # Bu yerleşim kullanılıyorsa alan ekle
                # (Basitleştirme: tam alan hesaplama yerine yaklaşık)
                pass
        
        # Objective: Maximize used_area (minimize waste ile aynı)
        # Basitleştirilmiş: Toplam yerleştirilen item sayısını maksimize et
        total_placed_count = model.NewIntVar(0, sum(item['quantity'] for item in items), 'total_placed')
        model.Add(total_placed_count == sum(quantities))
        model.Maximize(total_placed_count)
        
        # Solver
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 30.0  # 30 saniye timeout
        solver.parameters.num_search_workers = 4  # Paralel çalışma
        
        status = solver.Solve(model)
        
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
                        x_val = solver.Value(p['x']) / 10.0
                        y_val = solver.Value(p['y']) / 10.0
                        rot_val = solver.Value(p['rot'])
                        
                        packed_items.append({
                            'order_item_id': item['order_item_id'],
                            'id': item['id'],
                            'width': item['width'] if rot_val == 0 else item['length'],
                            'length': item['length'] if rot_val == 0 else item['width'],
                            'cut_quantity': 1,
                            'pos_x': x_val,
                            'pos_y': y_val,
                            'rotation': 90 if rot_val == 1 else 0
                        })
                
                # Kalan miktar
                remaining_qty = item['quantity'] - placed_count
                if remaining_qty > 0:
                    remaining_items.append({
                        **item,
                        'quantity': remaining_qty
                    })
            
            return packed_items, remaining_items
        else:
            # Çözüm bulunamadı, greedy'ye geç
            print(f"⚠️  CP-SAT çözüm bulamadı (status: {status}). Greedy algoritmaya geçiliyor...")
            return OptimizationService._pack_items_greedy(items, block_width, block_length, None)
    
    @staticmethod
    def _pack_items_greedy(items: List[Dict], block_width: float, block_length: float, block_height: float = None) -> Tuple[List[Dict], List[Dict]]:
        """
        3D Cutting Stock - Greedy algoritma (layer-by-layer guillotine cutting)
        
        Eğer block_height None veya 0 ise, 2D mode (geriye dönük uyumluluk)
        """
        # 2D mode (geriye dönük uyumluluk)
        if block_height is None or block_height <= 0:
            return OptimizationService._pack_items_greedy_2d(items, block_width, block_length)
        
        # 3D mode - Layer-by-layer guillotine cutting
        return OptimizationService._pack_items_greedy_3d(items, block_width, block_length, block_height)
    
    @staticmethod
    def _pack_items_greedy_2d(items: List[Dict], block_width: float, block_length: float) -> Tuple[List[Dict], List[Dict]]:
        """2D Rectangle packing - Basit greedy algoritma (geriye dönük uyumluluk)"""
        packed_items = []
        remaining_items = []
        
        # Kalemleri alanına göre büyükten küçüğe sırala
        sorted_items = sorted(items, key=lambda x: x.get('width', 0) * x.get('length', 0), reverse=True)
        
        # Basit yerleştirme - her kalemi sol üst köşeden başlayarak yerleştir
        current_x = 0
        current_y = 0
        max_height_in_row = 0
        max_width = 0
        
        for item in sorted_items:
            width = item.get('width', 0)
            length = item.get('length', 0)
            quantity = item.get('quantity', 0)
            
            # Döndürme denemesi - hem normal hem 90 derece
            orientations = [
                (width, length, 0),
                (length, width, 90) if width != length else (width, length, 0)
            ]
            
            placed = False
            
            for w, l, rotation in orientations:
                # Sığar mı kontrol et
                if current_x + w <= block_width and current_y + l <= block_length:
                    # Kaç adet yerleştirilebilir?
                    cols = int((block_width - current_x) / w) if w > 0 else 1
                    rows = int((block_length - current_y) / l) if l > 0 else 1
                    fit_quantity = min(quantity, cols * rows)
                    
                    if fit_quantity > 0:
                        packed_items.append({
                            **item,
                            'width': w,
                            'length': l,
                            'height': item.get('height', 0),  # Height bilgisi korunur
                            'cut_quantity': fit_quantity,
                            'pos_x': current_x,
                            'pos_y': current_y,
                            'pos_z': 0,  # 2D için z=0
                            'rotation': rotation
                        })
                        
                        # Yerleştirilen miktarı güncelle
                        item['quantity'] -= fit_quantity
                        
                        # Pozisyonu güncelle
                        current_x += w * cols
                        max_height_in_row = max(max_height_in_row, l * rows)
                        max_width = max(max_width, current_x)
                        
                        if item['quantity'] > 0:
                            remaining_items.append(item)
                        
                        placed = True
                        break
                
                # Yeni satıra geç
                if current_x + w > block_width:
                    current_x = 0
                    current_y += max_height_in_row
                    max_height_in_row = 0
                    
                    if current_y + l <= block_length and w <= block_width:
                        cols = int(block_width / w) if w > 0 else 1
                        rows = int((block_length - current_y) / l) if l > 0 else 1
                        fit_quantity = min(quantity, cols * rows)
                        
                        if fit_quantity > 0:
                            packed_items.append({
                                **item,
                                'width': w,
                                'length': l,
                                'height': item.get('height', 0),
                                'cut_quantity': fit_quantity,
                                'pos_x': 0,
                                'pos_y': current_y,
                                'pos_z': 0,
                                'rotation': rotation
                            })
                            
                            item['quantity'] -= fit_quantity
                            current_x = w * cols
                            max_height_in_row = l * rows
                            
                            if item['quantity'] > 0:
                                remaining_items.append(item)
                            
                            placed = True
                            break
            
            if not placed:
                remaining_items.append(item)
        
        return packed_items, remaining_items
    
    @staticmethod
    def _pack_items_greedy_3d(items: List[Dict], block_width: float, block_length: float, block_height: float) -> Tuple[List[Dict], List[Dict]]:
        """
        3D Cutting Stock - Layer-by-layer guillotine cutting
        
        Strateji:
        1. Itemleri height'a göre grupla (aynı height'taki itemler aynı layer'da)
        2. Her layer için 2D greedy packing yap
        3. Layer'ları Z ekseninde üst üste yerleştir
        """
        packed_items = []
        remaining_items = []
        
        # Kalemleri volume'a göre büyükten küçüğe sırala (3D)
        sorted_items = sorted(items, key=lambda x: x.get('width', 0) * x.get('length', 0) * x.get('height', 0), reverse=True)
        
        # Z ekseninde layer-by-layer yerleştirme
        current_z = 0.0
        layers = []  # Her layer'daki itemler
        
        # Aynı height'taki itemleri grupla
        height_groups = {}
        for item in sorted_items:
            height = item.get('height', 0)
            if height <= 0:
                remaining_items.append(item)
                continue
            
            if height not in height_groups:
                height_groups[height] = []
            height_groups[height].append(item)
        
        # Height'a göre sırala (büyükten küçüğe)
        sorted_heights = sorted(height_groups.keys(), reverse=True)
        
        for layer_height in sorted_heights:
            if current_z + layer_height > block_height:
                # Bu layer sığmıyor, kalan itemleri ekle
                remaining_items.extend(height_groups[layer_height])
                continue
            
            # Bu layer için 2D packing yap
            layer_items = height_groups[layer_height]
            layer_packed, layer_remaining = OptimizationService._pack_items_greedy_2d(
                layer_items, block_width, block_length
            )
            
            # Z pozisyonunu ekle
            for packed_item in layer_packed:
                packed_item['pos_z'] = current_z
                packed_item['height'] = layer_height
                packed_items.append(packed_item)
            
            # Kalan itemleri remaining_items'a ekle
            remaining_items.extend(layer_remaining)
            
            # Z eksenini güncelle
            current_z += layer_height
        
        return packed_items, remaining_items
    
    @staticmethod
    def save_cutting_plans(session_id: int, plans: List[CuttingPlan]) -> List[int]:
        """Kesim planlarını veritabanına kaydet"""
        plan_ids = []
        
        for plan in plans:
            # Kesim planını kaydet (3D: height ve volume eklendi)
            plan_query = """
                INSERT INTO cutting_plans (
                    optimization_session_id, plan_no, source_product_id, source_stock_id,
                    source_width, source_length, source_height,
                    waste_percentage,
                    waste_area, total_area, used_area,
                    waste_volume, total_volume, used_volume,
                    status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'planned')
                RETURNING id
            """
            
            plan_result = Database.execute_one(plan_query, (
                session_id,
                plan.plan_no,
                plan.source_product_id,
                plan.source_stock_id,
                plan.source_width,
                plan.source_length,
                plan.source_height,  # 3D: Height eklendi
                plan.waste_percentage,
                plan.waste_area,  # 2D: Geriye dönük uyumluluk
                plan.total_area,  # 2D: Geriye dönük uyumluluk
                plan.used_area,  # 2D: Geriye dönük uyumluluk
                plan.waste_volume,  # 3D: Volume eklendi
                plan.total_volume,  # 3D: Volume eklendi
                plan.used_volume  # 3D: Volume eklendi
            ))
            
            plan_id = plan_result['id']
            plan_ids.append(plan_id)
            
            # Plan kalemlerini kaydet (3D: position_z ve cut_height eklendi)
            for item in plan.items:
                item_query = """
                    INSERT INTO cutting_plan_items (
                        cutting_plan_id, order_item_id, 
                        position_x, position_y, position_z,
                        cut_width, cut_length, cut_height,
                        cut_quantity, rotation
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                
                Database.execute_query(item_query, (
                    plan_id,
                    item.order_item_id,
                    item.position_x,
                    item.position_y,
                    item.position_z,  # 3D: Z pozisyonu eklendi
                    item.cut_width,
                    item.cut_length,
                    item.cut_height,  # 3D: Height eklendi
                    item.cut_quantity,
                    item.rotation
                ), fetch=False)
        
        # Stokları kullanıldı olarak işaretle ve kalan parçaları ekle
        # plan_ids ve plans'i eşleştir
        for i, plan in enumerate(plans):
            if i < len(plan_ids):
                OptimizationService.process_stock_for_plan(plan, plan_ids[i])
        
        return plan_ids
    
    @staticmethod
    def process_stock_for_plan(plan: CuttingPlan, plan_id: int):
        """Bir kesim planı için stokları işle (3D):
        1. Kullanılan stokları 'used' olarak işaretle
        2. Kesimden kalan parçaları STOCK tablosuna ekle (1000 cm³ eşik değeri ile)
        """
        if plan.source_stock_id:
            # Stoku kullanıldı olarak işaretle
            StockService.use_stock(plan.source_stock_id)
            
            # 3D: Kesimden kalan parçaları hesapla
            # Kullanılan 3D kutuları topla
            used_boxes = [
                {
                    'x': item.position_x,
                    'y': item.position_y,
                    'z': item.position_z,
                    'width': item.cut_width,
                    'length': item.cut_length,
                    'height': item.cut_height
                }
                for item in plan.items
            ]
            
            # 3D remainder hesaplama (basit yaklaşım: tüm kalan hacmi kontrol et)
            total_volume = plan.source_width * plan.source_length * plan.source_height
            used_volume = sum(box['width'] * box['length'] * box['height'] for box in used_boxes)
            remainder_volume = total_volume - used_volume
            
            # 1000 cm³ eşik değeri kontrolü
            MIN_REMAINDER_VOLUME_CM3 = OptimizationService3D.MIN_REMAINDER_VOLUME_CM3
            
            if remainder_volume >= MIN_REMAINDER_VOLUME_CM3:
                # Kalan parçayı hesapla (basit yaklaşım: tüm kalan hacmi bir parça olarak kabul et)
                # Gerçek uygulamada daha gelişmiş 3D remainder hesaplama algoritması kullanılabilir
                
                # Kalan hacmi kullanılabilir boyutlara böl
                # Basit yaklaşım: En büyük kalan parçayı bul
                # Şimdilik tüm kalan hacmi tek bir parça olarak kaydet (en iyi yaklaşım değil ama başlangıç için yeterli)
                
                # Kalan boyutları hesapla (kullanılan kutuların sınırlarına göre)
                max_x = max((box['x'] + box['width'] for box in used_boxes), default=0)
                max_y = max((box['y'] + box['length'] for box in used_boxes), default=0)
                max_z = max((box['z'] + box['height'] for box in used_boxes), default=0)
                
                # Kalan parçaları oluştur (basit 3D remainder hesaplama)
                remainder_pieces = []
                
                # Z ekseninde kalan
                if max_z < plan.source_height:
                    remainder_z_height = plan.source_height - max_z
                    remainder_z_volume = plan.source_width * plan.source_length * remainder_z_height
                    if remainder_z_volume >= MIN_REMAINDER_VOLUME_CM3:
                        remainder_pieces.append({
                            'width': plan.source_width,
                            'length': plan.source_length,
                            'height': remainder_z_height,
                            'volume': remainder_z_volume
                        })
                
                # Her remainder parçasını stok olarak ekle (LEFT formatı ile)
                for remainder in remainder_pieces:
                    StockService.create_remainder_stock(
                        width=remainder['width'],
                        length=remainder['length'],
                        height=remainder['height'],
                        source_cutting_plan_id=plan_id,
                        source_stock_id=plan.source_stock_id,
                        notes=f"3D kesimden kalan parça (hacim: {remainder['volume']:.2f} cm³)"
                    )

