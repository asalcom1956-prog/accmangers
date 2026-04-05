@echo off
chcp 65001 >nul
echo =====================================
echo    نظام بناء الـ EXE والرفع التلقائي
echo =====================================
echo.

set /p version="اكتب رقم الإصدار الجديد (مثلاً v1.2): "

echo.
echo [1/4] جاري تحويل البرنامج الى ملف EXE (قد يستغرق دقيقة)...
pyinstaller --noconfirm --onefile --windowed --name "SalesSystem_Update" main.py

echo.
echo [2/4] جاري حفظ الكود المصدري...
git add .
git commit -m "تحديث للإصدار %version%"

echo.
echo [3/4] جاري الرفع إلى مستودع GitHub...
git push origin main

echo.
echo [4/4] جاري اصدار التحديث (Release) ورفع ملف الـ EXE للمستخدمين...
gh release create %version% "dist\SalesSystem_Update.exe" --title "الإصدار %version%" --notes "تم إضافة ميزات جديدة وتحسين الأداء."

echo.
echo =====================================
echo ✅ تمت العملية بنجاح! ملف الـ EXE جاهز للتحميل الان بالموقع.
echo =====================================
pause