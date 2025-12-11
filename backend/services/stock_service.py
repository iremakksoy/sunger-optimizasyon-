"""
Stok Yönetimi Servisleri
Ham bloklar ve kesimden kalan parçaları yönetir
"""
from database import Database
from typing import List, Dict, Optional
import math

class StockService:
    @staticmethod
    def get_available_stock(
        min_width: Optional[float] = None,
        min_length: Optional[float] = None,
        stock_type: Optional[str] = None
    ) -> List[Dict]:
        """Kullanılabilir stokları getir
        
        Args:
            min_width: Minimum genişlik filtresi
            min_length: Minimum uzunluk filtresi
            stock_type: 'original' veya 'remainder' filtresi
        """
        query = """
            SELECT 
                s.id,
                s.stock_code,
                s.product_id,
                s.stock_type,
                s.width,
                s.length,
                s.height,
                s.source_cutting_plan_id,
                s.source_stock_id,
                s.status,
                s.notes,
                p.stock_code as product_stock_code,
                p.stock_name as product_stock_name
            FROM stock s
            LEFT JOIN products p ON s.product_id = p.id
            WHERE s.status = 'available'
        """
        params = []
        
        if stock_type:
            query += " AND s.stock_type = %s"
            params.append(stock_type)
        
        if min_width:
            query += " AND s.width >= %s"
            params.append(min_width)
        
        if min_length:
            query += " AND s.length >= %s"
            params.append(min_length)
        
        query += " ORDER BY s.stock_type ASC, s.width DESC, s.length DESC"
        
        return Database.execute_query(query, tuple(params) if params else None)
    
    @staticmethod
    def create_raw_stock(
        width: float,
        length: float,
        height: float = 0,
        stock_code: Optional[str] = None,
        notes: Optional[str] = None,
        excel_upload_id: Optional[int] = None
    ) -> int:
        """Product_id olmadan ham sünger stoku oluştur
        
        Args:
            width: Genişlik (En)
            length: Uzunluk (Boy)
            height: Yükseklik (varsayılan: 0)
            stock_code: Stok kodu (opsiyonel, otomatik oluşturulabilir)
            notes: Notlar
        
        Returns:
            Oluşturulan stok ID
        """
        # Stok kodu yoksa otomatik oluştur
        if not stock_code:
            from datetime import datetime
            date_str = datetime.now().strftime('%Y%m%d')
            # Bugün oluşturulan ham stok sayısını bul
            count_result = Database.execute_one(
                """
                SELECT COUNT(*) as count 
                FROM stock 
                WHERE stock_type = 'original' 
                AND product_id IS NULL 
                AND DATE(created_at) = CURRENT_DATE
                """
            )
            count = (count_result.get('count', 0) or 0) + 1
            import random
            random_suffix = random.randint(1000, 9999)
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            stock_code = f"HAM-{date_str}-{timestamp}-{random_suffix}-{count:05d}"
        
        # Benzersiz kod kontrolü
        import random
        max_retries = 5
        retry_count = 0
        original_stock_code = stock_code
        
        while retry_count < max_retries:
            try:
                if excel_upload_id:
                    result = Database.execute_one(
                        """
                        INSERT INTO stock (
                            stock_code, product_id, stock_type,
                            width, length, height, status, notes, excel_upload_id
                        ) VALUES (%s, NULL, 'original', %s, %s, %s, 'available', %s, %s)
                        RETURNING id
                        """,
                        (stock_code, width, length, height, notes, excel_upload_id)
                    )
                else:
                    result = Database.execute_one(
                        """
                        INSERT INTO stock (
                            stock_code, product_id, stock_type,
                            width, length, height, status, notes
                        ) VALUES (%s, NULL, 'original', %s, %s, %s, 'available', %s)
                        RETURNING id
                        """,
                        (stock_code, width, length, height, notes)
                    )
                return result['id']
            except Exception as e:
                # Unique constraint hatası ise yeni kod oluştur
                if 'unique' in str(e).lower() or 'duplicate' in str(e).lower():
                    retry_count += 1
                    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
                    random_suffix = random.randint(1000, 9999)
                    microsecond = datetime.now().microsecond
                    stock_code = f"{original_stock_code}-{microsecond}-{random_suffix}"
                else:
                    # Başka bir hata ise fırlat
                    raise
        
        # Tüm denemeler başarısız oldu
        raise ValueError(f"Benzersiz stok kodu oluşturulamadı (max retries: {max_retries})")
    
    @staticmethod
    def create_stock_from_product(
        product_id: int,
        quantity: int = 1,
        width: Optional[float] = None,
        length: Optional[float] = None,
        height: Optional[float] = None,
        excel_upload_id: Optional[int] = None
    ) -> List[int]:
        """Products tablosundan stok oluştur (ham blok)
        
        Args:
            product_id: Ürün ID
            quantity: Kaç adet stok oluşturulacak
            width, length, height: Override değerler (opsiyonel)
        
        Returns:
            Oluşturulan stok ID'lerinin listesi
        """
        # Ürün bilgilerini al
        product = Database.execute_one(
            "SELECT stock_code, width, length, height FROM products WHERE id = %s",
            (product_id,)
        )
        
        if not product:
            raise ValueError(f"Ürün bulunamadı: {product_id}")
        
        stock_code = product['stock_code']
        stock_width = width if width is not None else float(product.get('width', 0))
        stock_length = length if length is not None else float(product.get('length', 0))
        stock_height = height if height is not None else float(product.get('height', 0))
        
        # Mevcut stok kodlarını kontrol et (benzersiz kod üretmek için)
        from datetime import datetime
        import random
        import time
        
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        base_stock_code = str(stock_code).replace(' ', '-').replace('.', '-')
        
        # Tüm stok kodlarını önceden oluştur (bulk insert için)
        stock_codes = []
        base_time = time.time() * 1000000  # Microsecond precision için
        
        for i in range(quantity):
            random_suffix = random.randint(1000, 9999)
            microsecond = int((base_time + i) % 1000000)
            unique_id = int(base_time) + i  # Her item için benzersiz
            if quantity > 1:
                stock_code_unique = f"{base_stock_code}-STK-{timestamp}-{unique_id}-{random_suffix}-{i+1}"
            else:
                stock_code_unique = f"{base_stock_code}-STK-{timestamp}-{unique_id}-{random_suffix}"
            stock_codes.append(stock_code_unique)
        
        # Bulk insert - PostgreSQL'in çoklu VALUES desteğini kullan
        # Her seferinde 100 kayıt ekleyerek performansı artır
        CHUNK_SIZE = 100
        stock_ids = []
        
        for chunk_start in range(0, len(stock_codes), CHUNK_SIZE):
            chunk_codes = stock_codes[chunk_start:chunk_start + CHUNK_SIZE]
            
            # Çoklu VALUES oluştur
            values_placeholders = []
            params_list = []
            for stock_code_unique in chunk_codes:
                if excel_upload_id:
                    values_placeholders.append("(%s, %s, 'original', %s, %s, %s, 'available', %s)")
                    params_list.extend([stock_code_unique, product_id, stock_width, stock_length, stock_height, excel_upload_id])
                else:
                    values_placeholders.append("(%s, %s, 'original', %s, %s, %s, 'available', NULL)")
                    params_list.extend([stock_code_unique, product_id, stock_width, stock_length, stock_height])
            
            if excel_upload_id:
                query = f"""
                    INSERT INTO stock (
                        stock_code, product_id, stock_type,
                        width, length, height, status, excel_upload_id
                    ) VALUES {', '.join(values_placeholders)}
                    RETURNING id
                """
            else:
                query = f"""
                    INSERT INTO stock (
                        stock_code, product_id, stock_type,
                        width, length, height, status
                    ) VALUES {', '.join(values_placeholders)}
                    RETURNING id
                """
            
            # Bulk insert yap ve ID'leri al
            results = Database.execute_query(query, tuple(params_list), fetch=True)
            chunk_ids = [row['id'] for row in results]
            stock_ids.extend(chunk_ids)
        
        return stock_ids
    
    @staticmethod
    def create_remainder_stock(
        width: float,
        length: float,
        height: float,
        source_cutting_plan_id: int,
        source_stock_id: int,
        notes: Optional[str] = None
    ) -> int:
        """Kesimden kalan parça için stok oluştur
        
        Args:
            width, length, height: Kalan parçanın boyutları
            source_cutting_plan_id: Hangi kesim planından kaldı
            source_stock_id: Hangi stoktan kesildi
            notes: Notlar
        
        Returns:
            Oluşturulan stok ID
        """
        # Stok kodu oluştur (LEFT-YYYYMMDD-NNN formatı)
        # Önce LEFT formatını dene, yoksa eski REMAINDER formatını kullan
        try:
            stock_code_result = Database.execute_one("SELECT generate_left_stock_code() as code")
            stock_code = stock_code_result['code']
        except Exception:
            # Fallback: Eski format (geriye dönük uyumluluk)
            stock_code_result = Database.execute_one("SELECT generate_remainder_stock_code() as code")
            stock_code = stock_code_result['code']
        
        result = Database.execute_one(
            """
            INSERT INTO stock (
                stock_code, stock_type, width, length, height,
                source_cutting_plan_id, source_stock_id, status, notes
            ) VALUES (%s, 'remainder', %s, %s, %s, %s, %s, 'available', %s)
            RETURNING id
            """,
            (stock_code, width, length, height, source_cutting_plan_id, source_stock_id, notes)
        )
        
        return result['id']
    
    @staticmethod
    def reserve_stock(stock_id: int) -> bool:
        """Stoku rezerve et (optimizasyon sırasında kullanım için)
        
        Args:
            stock_id: Stok ID
        
        Returns:
            Başarılı ise True
        """
        Database.execute_query(
            """
            UPDATE stock 
            SET status = 'reserved', updated_at = CURRENT_TIMESTAMP
            WHERE id = %s AND status = 'available'
            """,
            (stock_id,),
            fetch=False
        )
        return True
    
    @staticmethod
    def use_stock(stock_id: int) -> bool:
        """Stoku kullanıldı olarak işaretle
        
        Args:
            stock_id: Stok ID
        
        Returns:
            Başarılı ise True
        """
        Database.execute_query(
            """
            UPDATE stock 
            SET status = 'used', updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """,
            (stock_id,),
            fetch=False
        )
        return True
    
    @staticmethod
    def release_reserved_stock(stock_id: int) -> bool:
        """Rezerve edilmiş stoku tekrar kullanılabilir yap
        
        Args:
            stock_id: Stok ID
        
        Returns:
            Başarılı ise True
        """
        Database.execute_query(
            """
            UPDATE stock 
            SET status = 'available', updated_at = CURRENT_TIMESTAMP
            WHERE id = %s AND status = 'reserved'
            """,
            (stock_id,),
            fetch=False
        )
        return True
    
    @staticmethod
    def calculate_remainder_areas(
        block_width: float,
        block_length: float,
        used_areas: List[Dict]  # [{'x': 0, 'y': 0, 'width': 100, 'length': 100}, ...]
    ) -> List[Dict]:
        """Kesimden kalan parçaları hesapla
        
        Args:
            block_width: Blok genişliği
            block_length: Blok uzunluğu
            used_areas: Kullanılan alanların listesi (x, y, width, length)
        
        Returns:
            Kalan parçaların listesi [{'width': 100, 'length': 50, 'area': 5000}, ...]
        """
        # Basit bir algoritma: Kalan alanları hesapla
        # Gerçek uygulamada daha gelişmiş algoritmalar kullanılabilir
        
        total_area = block_width * block_length
        used_total = sum(area['width'] * area['length'] for area in used_areas)
        remainder_area = total_area - used_total
        
        if remainder_area < 100:  # Çok küçük kalan parçalar için kaydetme
            return []
        
        # Basit yaklaşım: Kalan alanları dikdörtgen parçalara böl
        # Gerçek uygulamada daha gelişmiş algoritmalar gerekebilir
        
        remainders = []
        
        # Kullanılan alanları sırala
        used_sorted = sorted(used_areas, key=lambda a: (a['y'], a['x']))
        
        # Basit kalan parça hesaplama
        # Şimdilik tüm kalan alanı tek bir parça olarak döndür
        # Gerçek uygulamada daha detaylı hesaplama yapılabilir
        
        # Örnek: Kalan alanların hesaplanması için basit bir yaklaşım
        current_y = 0
        for used in used_sorted:
            if used['y'] > current_y:
                # Üstte kalan alan
                remainder_width = block_width
                remainder_length = used['y'] - current_y
                if remainder_width > 10 and remainder_length > 10:  # Minimum boyut kontrolü
                    remainders.append({
                        'width': remainder_width,
                        'length': remainder_length,
                        'area': remainder_width * remainder_length
                    })
                current_y = used['y'] + used['length']
        
        # Altta kalan alan
        if current_y < block_length:
            remainder_width = block_width
            remainder_length = block_length - current_y
            if remainder_width > 10 and remainder_length > 10:
                remainders.append({
                    'width': remainder_width,
                    'length': remainder_length,
                    'area': remainder_width * remainder_length
                })
        
        return remainders
    
    @staticmethod
    def get_stock_by_id(stock_id: int) -> Optional[Dict]:
        """Stok bilgisini ID ile getir"""
        return Database.execute_one(
            """
            SELECT 
                s.*,
                p.stock_code as product_stock_code,
                p.stock_name as product_stock_name
            FROM stock s
            LEFT JOIN products p ON s.product_id = p.id
            WHERE s.id = %s
            """,
            (stock_id,)
        )
    
    @staticmethod
    def delete_stock(stock_id: int) -> bool:
        """Stok kaydını sil (database'den tamamen sil)"""
        Database.execute_query(
            """
            DELETE FROM stock 
            WHERE id = %s
            """,
            (stock_id,),
            fetch=False
        )
        return True
    
    @staticmethod
    def delete_stocks_bulk(stock_ids: List[int]) -> int:
        """Toplu stok silme"""
        if not stock_ids:
            return 0
        
        deleted_count = Database.execute_query(
            """
            DELETE FROM stock 
            WHERE id = ANY(%s)
            """,
            (stock_ids,),
            fetch=False
        )
        return deleted_count
    
    @staticmethod
    def delete_stocks_by_codes(stock_codes: List[str]) -> int:
        """Stok kodlarına göre toplu silme"""
        if not stock_codes:
            return 0
        
        deleted_count = Database.execute_query(
            """
            DELETE FROM stock 
            WHERE stock_code = ANY(%s)
            """,
            (stock_codes,),
            fetch=False
        )
        return deleted_count
    
    @staticmethod
    def delete_all_stock() -> int:
        """Tüm stok kayıtlarını sil (DİKKATLİ KULLAN!)
        
        Returns:
            Silinen kayıt sayısı
        """
        # Önce kaç kayıt olduğunu sayalım
        count_result = Database.execute_one("SELECT COUNT(*) as count FROM stock")
        count = count_result['count'] if count_result else 0
        
        if count > 0:
            # Tüm stok kayıtlarını sil
            Database.execute_query("DELETE FROM stock", fetch=False)
        
        return count

