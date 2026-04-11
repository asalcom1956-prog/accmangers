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
    print(f"--- جاري تنفيذ: {' '.join(command)} ---")
    result = subprocess.run(command, shell=True)
    if result.returncode != 0:
        print("❌ فشل تنفيذ الأمر!")
        exit(1)

def main():
    # 1. قراءة وتحديث رقم النسخة
    if not os.path.exists(VERSION_FILE):
        with open(VERSION_FILE, "w") as f: f.write("v1.0.0")
    
    with open(VERSION_FILE, "r") as f:
        curr_v = f.read().strip()
    
    new_v = increment_version(curr_v)
    print(f"🚀 التحديث من {curr_v} إلى {new_v}")

    # 2. بناء ملف الـ EXE
    # نستخدم نفس الأمر اللي تعودت عليه
    run_command(["pyinstaller", "--noconsole", "--onefile", MAIN_FILE])

    # 3. تحديث ملف النسخة محلياً
    with open(VERSION_FILE, "w") as f:
        f.write(new_v)

    # 4. رفع الكود للكيت هاب (Git Push)
    run_command(["git", "add", "."])
    run_command(["git", "commit", "-m", f"تحديث تلقائي للإصدار {new_v}"])
    run_command(["git", "push"])

    # 5. إنشاء ريليس (Release) ورفع الـ EXE
    print(f"📦 جاري رفع الملف إلى ريليس كيت هاب...")
    # الأمر النهائي لإنشاء ريليس ورفع الملف الموجود في مجلد dist
    run_command([
        "gh", "release", "create", new_v, 
        f"dist/{EXE_NAME}", 
        "--title", f"إصدار {new_v}", 
        "--notes", "تحديث تلقائي للنظام المحاسبي"
    ])

    print(f"✅ تم كل شيء بنجاح! النسخة الجديدة {new_v} الآن على السيرفر.")

if __name__ == "__main__":
    main()