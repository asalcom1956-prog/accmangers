@echo off
chcp 65001 >nul
echo =====================================
echo    نظام بناء الـ EXE والرفع التلقائي
echo =====================================
echo.

set /p version="اكتب رقم الإصدار الجديد (مثلاً v1.0): "

echo.
echo [1/4] جاري تحويل البرنامج الى ملف EXE (قد يستغرق دقيقة او دقيقتين)...
:: هذا الأمر يحول البايثون إلى ملف تنفيذي مخفي الشاشة السوداء
pyinstaller --noconfirm --onefile --windowed --name "SalesSystem" main.py

echo.
echo [2/4] جاري حفظ التعديلات...
git add .
git commit -m "تحديث للإصدار %version%" >nul 2>&1 || echo (لا توجد تعديلات على الملفات النصية)

echo.
echo [3/4] جاري الرفع إلى مستودع GitHub...
git push origin main

echo.
echo [4/4] جاري اصدار التحديث (Release) ورفع ملف الـ EXE للمستخدمين...
gh release create %version% "dist\SalesSystem.exe" --title "الإصدار %version%" --notes "تم إطلاق التحديث الجديد لنظام المبيعات."

echo.
echo =====================================
echo ✅ تمت العملية بنجاح! ملف الـ EXE جاهز للتحميل الان بالموقع.
echo =====================================
pause