"""Data Warehouse Connection Manager"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager


class DataWarehouseConnection:
    def __init__(self):
        self.host = os.getenv("DW_HOST", "localhost")
        self.port = int(os.getenv("DW_PORT", 5432))
        self.database = os.getenv("DW_DB", "data_lakehouse")
        self.user = os.getenv("DW_USER", "dw_user")
        self.password = os.getenv("DW_PASSWORD", "dw_password")

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = psycopg2.connect(
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            password=self.password,
        )
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def get_cursor(self, commit=True):
        """Context manager for database cursors"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            try:
                yield cursor
                if commit:
                    conn.commit()
            except Exception as e:
                conn.rollback()
                raise e
            finally:
                cursor.close()

    def execute_query(self, query, params=None):
        """Execute query and return results"""
        with self.get_cursor(commit=False) as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchall()

    def execute_update(self, query, params=None):
        """Execute update/insert/delete query"""
        with self.get_cursor(commit=True) as cursor:
            cursor.execute(query, params or ())
            return cursor.rowcount
