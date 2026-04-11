# deploy.py
import os
import subprocess
import time

# الإعدادات
VERSION_FILE = "version.txt"
EXE_NAME = "main.exe" # اسم الملف الناتج
MAIN_FILE = "main.py"

def increment_version(version):
    # تنظيف النص من الفراغات وحرف الـ v الزائد
    clean_v = version.strip().lower().lstrip('v')
    
    # إذا كان الملف فارغاً، نبدأ بإصدار أساسي
    if not clean_v:
        return 'v1.0.0'
        
    parts = clean_v.split('.')
    
    try:
        # زيادة آخر رقم بمقدار 1
        parts[-1] = str(int(parts[-1]) + 1)
    except (ValueError, IndexError):
        # في حال وجود خطأ بتنسيق النص داخل الملف
        return 'v1.0.0'
        
    return 'v' + '.'.join(parts)

def run_command(command):
    print(f"--- Progress: {' '.join(command)} ---")
    result = subprocess.run(command, shell=True)
    if result.returncode != 0:
        print("❌ ERROR: فشل تنفيذ الأمر!")
        exit(1)

def main():
    # 1. قراءة وتحديث رقم النسخة
    if not os.path.exists(VERSION_FILE):
        with open(VERSION_FILE, "w") as f: f.write("v1.0.0")
    
    with open(VERSION_FILE, "r") as f:
        curr_v = f.read().strip()
    
    new_v = increment_version(curr_v)
    print(f"🚀 UPDATING {curr_v} إلى {new_v}")

    # 2. بناء ملف الـ EXE مع تنظيف الملفات المؤقتة
    # أضفنا --clean لضمان بناء نسخة خالية من مخلفات البناء القديمة
    run_command(["pyinstaller", "--noconsole", "--onefile", "--clean", MAIN_FILE])

    # 3. تحديث ملف النسخة محلياً
    with open(VERSION_FILE, "w") as f:
        f.write(new_v)

    # 4. رفع الكود للكيت هاب (Git Push)
    run_command(["git", "add", "."])
    run_command(["git", "commit", "-m", f"update to {new_v}"])
    run_command(["git", "push"])

    # 5. إنشاء ريليس (Release) ورفع الـ EXE
    print(f"📦 جاري رفع الملف إلى GITHUB REALEASE...")
    run_command([
        "gh", "release", "create", new_v, 
        f"dist/{EXE_NAME}", 
        "--title", f"Version {new_v}", 
        "--notes", f"تحديث تلقائي للنظام المحاسبي - إصدار {new_v}"
    ])

    print(f"✅ DONE {new_v} ON SERVER")

if __name__ == "__main__":
    main()