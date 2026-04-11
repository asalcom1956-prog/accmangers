# database/connection.py
import sqlite3
import os
import sys

def get_db_connection():
    """هذه الدالة تضمن فتح قاعدة البيانات الأصلية بجانب ملف البرنامج دائماً"""
    if getattr(sys, 'frozen', False):
        # إذا كان البرنامج يشتغل كملف exe
        base_dir = os.path.dirname(sys.executable)
    else:
        # إذا كان يشتغل ككود بايثون (نصعد مستوى واحد من مجلد database للمجلد الرئيسي)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # المسار النهائي لقاعدة البيانات (تأكد أن الملف موجود بالمجلد الرئيسي للبرنامج)
    db_path = os.path.join(base_dir, "accounting_system.db")
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# هذي الأسطر هي "الجوهر" لحل مشكلة الـ ImportError
# نسوي Alias (أسماء مستعارة) حتى أي ملف يستدعي أي اسم يشتغل فورا
get_connection = get_db_connection
connection = get_db_connection