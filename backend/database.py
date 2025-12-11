"""
Veritabanı bağlantı yönetimi
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from config import DB_CONFIG

class Database:
    @staticmethod
    @contextmanager
    def get_connection():
        """Veritabanı bağlantısı context manager"""
        conn = None
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            yield conn
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()

    @staticmethod
    def get_cursor(conn=None):
        """Dictionary cursor al"""
        if conn:
            return conn.cursor(cursor_factory=RealDictCursor)
        else:
            with Database.get_connection() as conn:
                return conn.cursor(cursor_factory=RealDictCursor)

    @staticmethod
    def execute_query(query, params=None, fetch=True):
        """Query çalıştır"""
        with Database.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query, params)
            if fetch:
                return cursor.fetchall()
            return cursor.rowcount

    @staticmethod
    def execute_one(query, params=None):
        """Tek satır sorgusu"""
        with Database.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query, params)
            return cursor.fetchone()
    
    @staticmethod
    def execute_many(query, params_list):
        """Çoklu sorgu çalıştır (bulk insert için)"""
        with Database.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.executemany(query, params_list)
            return cursor.rowcount
    
    @staticmethod
    def execute_bulk_returning(query, params_list):
        """Bulk insert yap ve ID'leri döndür (RETURNING ile)"""
        with Database.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            ids = []
            for params in params_list:
                cursor.execute(query, params)
                result = cursor.fetchone()
                if result:
                    ids.append(result['id'])
            return ids

