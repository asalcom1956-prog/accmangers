# main.py
import os
import sys
import json
import threading
import webbrowser
import subprocess
import time
import requests
import shutil
import glob
from datetime import datetime
import customtkinter as ctk
from tkinter import ttk, messagebox
import ctypes  # للتعامل مع أوامر نظام الويندوز

# استدعاء وحدات الواجهات وقواعد البيانات
from database.models import init_db, get_cash_balance, get_due_installments
from ui.views.login_view import LoginView
from ui.views.purchase_view import PurchaseView
from ui.views.sales_view import SalesView
from ui.views.installment_sales_view import InstallmentSalesView
from ui.views.account_statement_view import AccountStatementView
from ui.views.account_balances_view import AccountBalancesView
from ui.views.inventory_audit_view import InventoryAuditView
from ui.views.closings_view import ClosingsView
from ui.views.financial_transactions_view import FinancialTransactionsView
from ui.views.backup_view import BackupView  # استدعاء واجهة النسخ الاحتياطي الجديدة

# ================= إدارة نسخة البرنامج تلقائياً =================
VERSION_FILE = "version.txt"

def get_local_version():
    """يقرأ رقم الإصدار من ملف خارجي لضمان عدم تكرار التحديث"""
    if os.path.exists(VERSION_FILE):
        try:
            with open(VERSION_FILE, "r") as f:
                return f.read().strip()
        except:
            pass
    return "v1.0.0"  # النسخة الافتراضية إذا لم يوجد الملف

# ================= الثوابت والإعدادات =================
FONT_BUTTON = ("Arial", 16, "bold")
FONT_BALANCE = ("Arial", 20, "bold")
FONT_TITLE = ("Arial", 22, "bold")
SETTINGS_FILE = "settings.json"

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"theme": "🌙 ليلي - أزرق", "zoom": "حجم الخط: عادي 100%"}

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error saving settings: {e}")

# ================= الفئة الرئيسية للبرنامج =================
class MainApp(ctk.CTk):
    def __init__(self):
        # ثوابت منع وضع السكون وإطفاء الشاشة
        ES_CONTINUOUS = 0x80000000
        ES_SYSTEM_REQUIRED = 0x00000001
        ES_DISPLAY_REQUIRED = 0x00000002
        super().__init__()
        
        # --- نظام النسخة الذكي ---
        self.current_version = get_local_version()
        self.github_repo = "asalcom1956-prog/accmangers" 
        
        init_db()
        self.app_settings = load_settings()
        
        self.title(f"نظام إدارة المبيعات الاحترافي - {self.current_version}")
        # منع الحاسبة من النوم أو إطفاء الشاشة أثناء عمل البرنامج
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED)
        
        # ربط إغلاق البرنامج بدالة تأكيد (لمنع الشوت داون المفاجئ)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        # --- الفول سكرين المضبوط ---
        self.geometry("1300x750")
        self.after(100, lambda: self.state('zoomed')) 

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=1)

        self.change_theme(self.app_settings["theme"], save=False)
        self.change_zoom(self.app_settings["zoom"], save=False)

        self.show_login_screen()

    def on_closing(self):
        # تطلع رسالة التأكيد
        if messagebox.askyesno("خروج", "هل تريد حقاً إغلاق البرنامج؟"):
            
            # --- التعديل: أخذ نسخة احتياطية صامتة قبل الخروج ---
            try:
                backup_dir = "Backups"
                if not os.path.exists(backup_dir):
                    os.makedirs(backup_dir)
                
                timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
                db_path = resource_path("accounting_system.db")
                
                if os.path.exists(db_path):
                    shutil.copy2(db_path, os.path.join(backup_dir, f"AutoBackup_{timestamp}.db"))
                
                # تنظيف ذكي: الاحتفاظ بآخر 30 نسخة فقط حتى لا تمتلئ الحاسبة
                backups = sorted(glob.glob(os.path.join(backup_dir, "AutoBackup_*.db")), key=os.path.getmtime)
                while len(backups) > 30:
                    os.remove(backups.pop(0))
            except Exception:
                pass # تجاوز في حال فشل النسخ لضمان إغلاق البرنامج
            
            # --- إعادة وضع الطاقة للحالة الطبيعية ---
            try:
                import ctypes
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000000) 
            except:
                pass
            
            # أوامر الإنهاء المتسلسل
            self.quit()    # يوقف حلقة البرنامج الأساسية
            self.destroy() # يحذف واجهة البرنامج من الذاكرة
            
            # الأمر القاضي (لقتل العملية من الويندوز فوراً)
            os._exit(0)

    # ================= دالات الدخول والتحديث الاحترافية =================
    def show_login_screen(self):
        self.login_view = LoginView(self, on_login_success=self.start_update_check, 
                                   settings=self.app_settings, 
                                   save_settings_callback=save_settings,
                                   fg_color=("gray95", "#17202A"))
        self.login_view.grid(row=0, column=0, columnspan=2, sticky="nsew")

    def start_update_check(self):
        if hasattr(self, 'login_view'):
            self.login_view.destroy()

        # واجهة الانتظار الاحترافية
        self.loading_label = ctk.CTkLabel(self, text="جاري فحص التحديثات من السيرفر...", font=("Arial", 22, "bold"), text_color="#3498DB")
        self.loading_label.place(relx=0.5, rely=0.5, anchor="center")

        threading.Thread(target=self.perform_update_check, daemon=True).start()

    def perform_update_check(self):
        try:
            url = f"https://api.github.com/repos/{self.github_repo}/releases/latest"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                latest_version = data.get("tag_name", "")
                
                if latest_version and latest_version != self.current_version:
                    download_url = next((a["browser_download_url"] for a in data.get("assets", []) if a["name"].endswith(".exe")), None)
                    
                    if download_url:
                        self.after(0, lambda: self.prompt_update(latest_version, download_url))
                        return

            self.after(0, self.enter_main_app)
        except Exception:
            self.after(0, self.enter_main_app)

    def prompt_update(self, new_version, download_url):
        if messagebox.askyesno("تحديث جديد متاح", f"تم العثور على إصدار جديد ({new_version}).\nهل تريد البدء بعملية التحديث الآن؟"):
            self.loading_label.configure(text=f"جاري تحميل إصدار {new_version}...", text_color="#E74C3C")
            
            # إظهار شريط التحميل الاحترافي
            self.update_progress = ctk.CTkProgressBar(self, width=400, height=20, corner_radius=10)
            self.update_progress.place(relx=0.5, rely=0.6, anchor="center")
            self.update_progress.set(0)

            self.lbl_download_status = ctk.CTkLabel(self, text="جاري الاتصال... (0 MB / 0 MB)", font=("Arial", 14))
            self.lbl_download_status.place(relx=0.5, rely=0.65, anchor="center")

            threading.Thread(target=self.download_and_apply_update, args=(download_url, new_version), daemon=True).start()
        else:
            self.enter_main_app()

    def download_and_apply_update(self, download_url, new_version):
        try:
            current_exe = sys.executable 
            exe_dir = os.path.dirname(current_exe)
            new_exe_name = "main_new.exe"
            new_exe_path = os.path.join(exe_dir, new_exe_name)
            bat_path = os.path.join(exe_dir, "update.bat")
            current_pid = os.getpid() 

            # التحميل مع حساب النسبة المئوية
            response = requests.get(download_url, stream=True)
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0

            with open(new_exe_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        percent = downloaded_size / total_size
                        self.after(0, lambda p=percent, d=downloaded_size, t=total_size: 
                                   self.update_ui_progress(p, d, t))

            # الكود السحري لملف الـ BAT لتجنب خطأ الـ DLL وقفل الملفات
            bat_content = f"""@echo off
timeout /t 5 /nobreak > NUL
taskkill /F /PID {current_pid} > NUL 2>&1
taskkill /F /IM "{os.path.basename(current_exe)}" > NUL 2>&1
echo {new_version} > "{VERSION_FILE}"
del /f /q "{os.path.basename(current_exe)}"
ren "{new_exe_name}" "{os.path.basename(current_exe)}"
timeout /t 2 /nobreak > NUL
start "" "{os.path.basename(current_exe)}"
del "%~f0"
"""
            with open(bat_path, 'w', encoding='utf-8') as bat_file:
                bat_file.write(bat_content)

            subprocess.Popen([bat_path], shell=True, cwd=exe_dir)
            os._exit(0)

        except Exception as e:
            messagebox.showerror("خطأ في التحديث", f"فشل تحميل التحديث: {e}")
            self.after(0, self.enter_main_app)

    def update_ui_progress(self, percent, downloaded, total):
        self.update_progress.set(percent)
        d_mb = downloaded / (1024 * 1024)
        t_mb = total / (1024 * 1024)
        self.lbl_download_status.configure(text=f"{int(percent*100)}% تم تحميل ({d_mb:.1f} MB من أصل {t_mb:.1f} MB)")

    def enter_main_app(self):
        if hasattr(self, 'loading_label'): self.loading_label.destroy()
        if hasattr(self, 'update_progress'): self.update_progress.destroy()
        if hasattr(self, 'lbl_download_status'): self.lbl_download_status.destroy()
        self.build_main_app_ui()

    # ================= بناء الواجهة الرئيسية =================
    def build_main_app_ui(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=("#E5E8E8", "#17202A"))
        self.sidebar_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="القائمة الرئيسية", font=FONT_TITLE, text_color=("#2C3E50", "#ECF0F1"))
        self.logo_label.pack(pady=30, padx=20)

        # التعديل: إضافة زر النسخ الاحتياطي للقائمة
        self.menu_buttons = [
            ("فاتورة مبيع (عادي)", self.open_sales_invoice),
            ("فاتورة مبيع (أقساط)", self.open_installment_invoice),
            ("فاتورة شراء", self.open_purchase_invoice),
            ("القبض والدفع (سندات)", self.open_financial_transactions),
            ("كشف حساب تفصيلي", self.open_account_statement),
            ("كشف أرصدة الحسابات", self.open_account_balances),
            ("جرد المستودع", self.open_inventory_audit),
            ("الختاميات والأرباح", self.open_closings),
            ("النسخ الاحتياطي 💾", self.open_backup_view)
        ]

        for text, command in self.menu_buttons:
            btn_color = ("#e74c3c", "#c0392b") if "أقساط" in text else ("#f39c12", "#d68910") if "النسخ" in text else ("#3498DB", "#1F6AA5")
            hover_color = ("#c0392b", "#922b21") if "أقساط" in text else ("#d68910", "#b9770e") if "النسخ" in text else ("#2980B9", "#144870")
            btn = ctk.CTkButton(self.sidebar_frame, text=text, command=command, font=FONT_BUTTON, height=45, corner_radius=8, fg_color=btn_color, hover_color=hover_color, text_color="white")
            btn.pack(fill="x", padx=15, pady=6)

        settings_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        settings_frame.pack(side="bottom", fill="x", pady=20, padx=15)
        
        ctk.CTkLabel(settings_frame, text="⚙️ إعدادات العرض", font=("Arial", 16, "bold"), text_color=("#D35400", "#F39C12")).pack(pady=(5, 10))
        
        self.theme_option = ctk.CTkOptionMenu(settings_frame, values=["🌙 ليلي - أزرق", "🌙 ليلي - أخضر", "☀️ نهاري - أزرق", "☀️ نهاري - أخضر"], command=self.change_theme, font=("Arial", 14, "bold"), fg_color=("#BDC3C7", "#34495e"), button_color=("#A6ACAF", "#2c3e50"), button_hover_color=("#909497", "#1a252f"), text_color=("#2C3E50", "white"))
        self.theme_option.pack(pady=5, fill="x")
        self.theme_option.set(self.app_settings["theme"])
        
        self.zoom_option = ctk.CTkOptionMenu(settings_frame, values=["حجم الخط: عادي 100%", "حجم الخط: متوسط 115%", "حجم الخط: كبير 130%"], command=self.change_zoom, font=("Arial", 14, "bold"), fg_color=("#BDC3C7", "#34495e"), button_color=("#A6ACAF", "#2c3e50"), button_hover_color=("#909497", "#1a252f"), text_color=("#2C3E50", "white"))
        self.zoom_option.pack(pady=5, fill="x")
        self.zoom_option.set(self.app_settings["zoom"])

        self.main_view = ctk.CTkFrame(self, corner_radius=15, fg_color=("#F2F3F4", "#1C2833"))
        self.main_view.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        self.notifications_frame = ctk.CTkFrame(self.main_view, fg_color="transparent")
        self.notifications_frame.place(relx=0.02, rely=0.85, anchor="sw") 
        
        self.balance_frame = ctk.CTkFrame(self.main_view, fg_color=("#FFFFFF", "#273746"), corner_radius=10, height=80)
        self.balance_frame.place(relx=0.02, rely=0.98, anchor="sw") 
        self.lbl_balance_title = ctk.CTkLabel(self.balance_frame, text="رصيد الصندوق الحالي", font=("Arial", 14, "bold"), text_color=("#7F8C8D", "#BDC3C7"))
        self.lbl_balance_title.pack(padx=20, pady=(10, 0))
        self.lbl_balance_value = ctk.CTkLabel(self.balance_frame, text="0 د.ع", font=FONT_BALANCE, text_color="#27ae60")
        self.lbl_balance_value.pack(padx=20, pady=(0, 10))

        self.current_view = None
        self.show_default_view()

    # ================= دوال الثيمات والإعدادات =================
    def change_zoom(self, choice, save=True):
        if "100%" in choice: ctk.set_widget_scaling(1.0); ctk.set_window_scaling(1.0)
        elif "115%" in choice: ctk.set_widget_scaling(1.15); ctk.set_window_scaling(1.15)
        elif "130%" in choice: ctk.set_widget_scaling(1.30); ctk.set_window_scaling(1.30)
        if save: self.app_settings["zoom"] = choice; save_settings(self.app_settings)
            
    def change_theme(self, choice, save=True):
        mode = "light" if "نهاري" in choice else "dark"
        color = "green" if "أخضر" in choice else "blue"
        ctk.set_appearance_mode(mode)
        ctk.set_default_color_theme(color)
        self.apply_global_treeview_style(mode)
        if save: self.app_settings["theme"] = choice; save_settings(self.app_settings)

    def apply_global_treeview_style(self, mode):
        style = ttk.Style()
        style.theme_use("default")
        font_rows = ("Arial", 12, "bold")
        font_headings = ("Arial", 14, "bold")
        if mode == "light":
            style.configure("Treeview", background="#FFFFFF", foreground="#2C3E50", rowheight=40, fieldbackground="#FFFFFF", borderwidth=0, font=font_rows)
            style.configure("Treeview.Heading", background="#3498DB", foreground="white", font=font_headings, borderwidth=0)
            style.map('Treeview', background=[('selected', '#D6EAF8')], foreground=[('selected', '#1B4F72')])
        else:
            style.configure("Treeview", background="#212F3D", foreground="#ECF0F1", rowheight=40, fieldbackground="#212F3D", borderwidth=0, font=font_rows)
            style.configure("Treeview.Heading", background="#2C3E50", foreground="white", font=font_headings, borderwidth=0)
            style.map('Treeview', background=[('selected', '#34495E')], foreground=[('selected', 'white')])

    # ================= دوال الواجهات =================
    def refresh_notifications(self):
        for widget in self.notifications_frame.winfo_children(): widget.destroy()
        due_list = get_due_installments()
        if not due_list: return
        for item in due_list:
            days = item['days_left']
            status_text = f"مستحق أقساط بعد {days} يوم" if days > 0 else "مستحق أقساط اليوم!" if days == 0 else f"متأخر عن السداد منذ {abs(days)} يوم!"
            alert_text = f"⚠️ الزبون: {item['full_name']} | الكفيل: {item['guarantor_name']} | {status_text} ({item['next_due_date']})"
            ctk.CTkLabel(self.notifications_frame, text=alert_text, font=("Arial", 14, "bold"), fg_color=("#e74c3c", "#c0392b"), text_color="white", corner_radius=5, padx=15, pady=5).pack(anchor="w", pady=2)

    def refresh_cash_balance(self):
        current_balance = get_cash_balance()
        self.lbl_balance_value.configure(text=f"{current_balance:,.0f} $")
        self.lbl_balance_value.configure(text_color="#E74C3C" if current_balance < 0 else "#27AE60")
        self.refresh_notifications()

    def clear_main_content(self):
        for widget in self.main_view.winfo_children():
            if widget not in (self.balance_frame, self.notifications_frame):
                widget.destroy()

    def show_default_view(self):
        self.refresh_cash_balance()
        self.clear_main_content()
        self.current_view = ctk.CTkLabel(self.main_view, text="نظام إدارة المبيعات - الواجهة الرئيسية", font=("Arial", 30, "bold"), text_color=("#2C3E50", "#ECF0F1"))
        self.current_view.place(relx=0.5, rely=0.4, anchor="center")

    def open_installment_invoice(self):
        self.clear_main_content()
        self.current_view = InstallmentSalesView(self.main_view, go_back_callback=self.show_default_view, refresh_balance_callback=self.refresh_cash_balance, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    def open_purchase_invoice(self):
        self.clear_main_content()
        self.current_view = PurchaseView(self.main_view, go_back_callback=self.show_default_view, refresh_balance_callback=self.refresh_cash_balance, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    def open_sales_invoice(self):
        self.clear_main_content()
        self.current_view = SalesView(self.main_view, go_back_callback=self.show_default_view, refresh_balance_callback=self.refresh_cash_balance, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    def open_financial_transactions(self):
        self.clear_main_content()
        self.current_view = FinancialTransactionsView(self.main_view, go_back_callback=self.show_default_view, refresh_balance_callback=self.refresh_cash_balance, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    def open_account_statement(self):
        self.clear_main_content()
        self.current_view = AccountStatementView(self.main_view, go_back_callback=self.show_default_view, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    def open_account_balances(self):
        self.clear_main_content()
        self.current_view = AccountBalancesView(self.main_view, go_back_callback=self.show_default_view, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    def open_inventory_audit(self):
        self.clear_main_content()
        self.current_view = InventoryAuditView(self.main_view, go_back_callback=self.show_default_view, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    def open_closings(self): 
        self.clear_main_content()
        self.current_view = ClosingsView(self.main_view, go_back_callback=self.show_default_view, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

    # --- دالة مسار النسخ الاحتياطي ---
    def open_backup_view(self):
        self.clear_main_content()
        self.current_view = BackupView(self.main_view, go_back_callback=self.show_default_view, fg_color="transparent")
        self.current_view.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()