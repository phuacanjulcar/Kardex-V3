import os
import psycopg2
from psycopg2.extras import DictCursor
import re
import time
import hashlib

from dotenv import load_dotenv
from core.paths import BASE_DIR

load_dotenv(os.path.join(BASE_DIR, '.env'))

DATABASE_URL = os.getenv("NEON_URL")

# Global anti-spam cache
_query_cache = {}

class PostgresCursorWrapper:
    def __init__(self, cursor):
        self._cursor = cursor
        self.lastrowid = None
        self.rowcount = 0
        self.description = cursor.description

    def execute(self, query, params=None):
        if query.strip().upper().startswith("PRAGMA"):
            return self

        # Replace ? with %s
        pg_query = query.replace('?', '%s')
        
        # intercept lastrowid for INSERTs
        is_insert = pg_query.strip().upper().startswith("INSERT")
        is_update = pg_query.strip().upper().startswith("UPDATE")
        
        # Anti-spam logic (Debouncer) for mutations
        if is_insert or is_update:
            q_hash = hashlib.md5(f"{pg_query}_{params}".encode()).hexdigest()
            now = time.time()
            if len(_query_cache) > 500:
                expired = [k for k, ts in _query_cache.items() if now - ts >= 0.8]
                for k in expired:
                    _query_cache.pop(k, None)
            if q_hash in _query_cache:
                if now - _query_cache[q_hash] < 0.8:  # 800ms debounce window
                    # Ignore duplicate spam query silently to prevent crashes
                    print(f"[DEBOUNCER] Ignorando query duplicado: {pg_query[:30]}...")
                    self.rowcount = 0
                    return self
            _query_cache[q_hash] = now

        if is_insert and "RETURNING" not in pg_query.upper():
            pg_query = pg_query.rstrip(" \t\r\n;") + " RETURNING id"

        try:
            self._cursor.execute(pg_query, params)
        except Exception as e:
            self._cursor.connection.rollback()
            raise e
            
        if is_insert:
            try:
                row = self._cursor.fetchone()
                if row:
                    self.lastrowid = row[0]
            except Exception:
                pass
                
        self.rowcount = self._cursor.rowcount
        self.description = self._cursor.description
        return self

    def fetchall(self):
        return self._cursor.fetchall()

    def fetchone(self):
        return self._cursor.fetchone()
        
    def fetchmany(self, size=None):
        return self._cursor.fetchmany(size)
        
    def close(self):
        self._cursor.close()
        
    def __iter__(self):
        return iter(self._cursor)

class PostgresConnectionWrapper:
    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        return PostgresCursorWrapper(self._conn.cursor(cursor_factory=DictCursor))

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()

def get_connection():
    if not DATABASE_URL:
        raise ValueError("NEON_URL no esta configurada en el archivo .env de la aplicacion.")
    
    conn = psycopg2.connect(DATABASE_URL)
    return PostgresConnectionWrapper(conn)

def init_db():
    pass

class SecurityLayer:
    @staticmethod
    def decrypt_db():
        pass
    @staticmethod
    def encrypt_db():
        pass

def get_next_sequence(doc_type, prefix):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT doc_number FROM document_history WHERE doc_type = %s AND doc_number LIKE %s ORDER BY id DESC LIMIT 1", (doc_type, f"{prefix}-%"))
        row = cursor.fetchone()
        conn.close()
        
        if row and row['doc_number']:
            parts = row['doc_number'].split('-')
            if len(parts) > 1 and parts[1].isdigit():
                return f"{prefix}-{(int(parts[1]) + 1):06d}"
        return f"{prefix}-000001"
    except Exception as e:
        print(f"Error generando secuencia: {e}")
        return f"{prefix}-000001"
