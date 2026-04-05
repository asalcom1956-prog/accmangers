# database/connection.py
import sqlite3

# اسم ملف قاعدة البيانات (سيتم إنشاؤه تلقائياً)
DB_NAME = "mobile_store.db"

def get_connection():
    """فتح اتصال بقاعدة البيانات"""
    conn = sqlite3.connect(DB_NAME)
    # هذا السطر يجعل البيانات تعود على شكل قاموس (Dictionary) ليسهل قراءتها لاحقاً
    conn.row_factory = sqlite3.Row 
    return conn