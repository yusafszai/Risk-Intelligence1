"""
Database Tools — SQLite CRUD operations for structured data work.
"""
import sqlite3
import json


def execute_query(db_path, sql, params=None):
    """Execute a SQL query and return results."""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)

        if sql.strip().upper().startswith("SELECT"):
            rows = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return {"success": True, "rows": rows, "count": len(rows)}
        else:
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            return {"success": True, "rowcount": affected}
    except Exception as e:
        return {"success": False, "error": str(e)}


def create_table(db_path, table_name, columns):
    """Create a table. columns is a dict of {name: type_str}."""
    cols = ", ".join(f"{name} {dtype}" for name, dtype in columns.items())
    sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({cols})"
    return execute_query(db_path, sql)


def insert_data(db_path, table_name, data):
    """Insert a row. data is a dict of {column: value}."""
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
    return execute_query(db_path, sql, list(data.values()))


def query_data(db_path, table_name, where=None, limit=100):
    """Query data from a table with optional WHERE clause."""
    sql = f"SELECT * FROM {table_name}"
    if where:
        sql += f" WHERE {where}"
    sql += f" LIMIT {limit}"
    return execute_query(db_path, sql)


def list_tables(db_path):
    """List all tables in a database."""
    return execute_query(
        db_path,
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )
