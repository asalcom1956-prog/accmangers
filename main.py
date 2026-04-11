# main.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import json
import os
import threading
import requests
import webbrowser
import sys
from ui.views.login_view import LoginView
from ui.views.purchase_view import PurchaseView
from ui.views.sales_view import SalesView
from ui.views.installment_sales_view import InstallmentSalesView
from ui.views.account_statement_view import AccountStatementView
from ui.views.account_balances_view import AccountBalancesView
from ui.views.inventory_audit_view import InventoryAuditView
from ui.views.closings_view import ClosingsView
from ui.views.financial_transactions_view import FinancialTransactionsView
from database.models import init_db, get_cash_balance, get_due_installments

FONT_BUTTON = ("Arial", 16, "bold")
FONT_BALANCE = ("Arial", 20, "bold")
FONT_TITLE = ("Arial", 22, "bold")
SETTINGS_FILE = "settings.json"
def resource_path(relative_path):
    """ هذه الدالة تجلب المسار الصحيح للملف سواء بالحاسبة مالتك أو بعد التحويل الى exe """
    try:
        # PyInstaller يحفظ الملفات هنا
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f: return json.load(f)
        except: pass
    return {"theme": "🌙 ليلي - أزرق", "zoom": "حجم الخط: عادي 100%"}

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f: json.dump(settings, f, ensure_ascii=False, indent=4)
    except: pass

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # --- إعدادات النظام والتحديثات ---
        self.current_version = "v1.0.0" # إصدار برنامجك الحالي
        self.github_repo = "asalcom1956-prog/accmangers" # ⚠️ استبدل هذا باسم حسابك ومستودعك في GitHub
        
        init_db()
        self.app_settings = load_settings()
        self.title(f"نظام إدارة المبيعات الاحترافي - {self.current_version}")
        self.geometry("1300x750")
        try: self.after(0, lambda: self.state('zoomed'))
        except: pass

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=1)

        self.change_theme(self.app_settings["theme"], save=False)
        self.change_zoom(self.app_settings["zoom"], save=False)

        self.show_login_screen()

    def show_login_screen(self):
        self.login_view = LoginView(self, on_login_success=self.build_main_app_ui, fg_color=("gray95", "#17202A"))
        self.login_view.grid(row=0, column=0, columnspan=2, sticky="nsew")

    def build_main_app_ui(self):
        if hasattr(self, 'login_view'):
            self.login_view.destroy()

        self.sidebar_frame = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=("#E5E8E8", "#17202A"))
        self.sidebar_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="القائمة الرئيسية", font=FONT_TITLE, text_color=("#2C3E50", "#ECF0F1"))
        self.logo_label.pack(pady=30, padx=20)

        self.menu_buttons = [
            ("فاتورة مبيع (عادي)", self.open_sales_invoice),
            ("فاتورة مبيع (أقساط)", self.open_installment_invoice),
            ("فاتورة شراء", self.open_purchase_invoice),
            ("القبض والدفع (سندات)", self.open_financial_transactions),
            ("كشف حساب تفصيلي", self.open_account_statement),
            ("كشف أرصدة الحسابات", self.open_account_balances),
            ("جرد المستودع", self.open_inventory_audit),
            ("الختاميات والأرباح", self.open_closings)
        ]

        for text, command in self.menu_buttons:
            btn_color = ("#e74c3c", "#c0392b") if "أقساط" in text else ("#3498DB", "#1F6AA5")
            hover_color = ("#c0392b", "#922b21") if "أقساط" in text else ("#2980B9", "#144870")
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
        
        # --- التحديث الجديد: زر البحث عن تحديثات أعلى اليسار ---
        self.btn_update = ctk.CTkButton(self.main_view, text="🔄 التحقق من التحديثات", font=("Arial", 12, "bold"), width=150, height=35,
                                        fg_color=("#BDC3C7", "#34495e"), hover_color=("#909497", "#1a252f"), text_color=("#2C3E50", "white"),
                                        command=self.check_update_thread)
        self.btn_update.place(relx=0.02, rely=0.02, anchor="nw")
        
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

    # ================= دوال نظام التحديثات عبر GitHub =================
    def check_update_thread(self):
        """بدء عملية البحث في مسار خلفي لتجنب تجميد الشاشة"""
        if self.github_repo == "asalcom1956-prog/accmangers":
            messagebox.showinfo("تنبيه", "يرجى وضع رابط مستودع GitHub الخاص بك في ملف main.py أولاً.")
            return
            
        self.btn_update.configure(text="⏳ جاري البحث...", state="disabled")
        threading.Thread(target=self.fetch_github_version, daemon=True).start()

    def fetch_github_version(self):
        """الاتصال بـ GitHub API"""
        try:
            url = f"https://api.github.com/repos/{self.github_repo}/releases/latest"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                latest_version = data.get("tag_name", "")
                release_url = data.get("html_url", "")
                
                # توجيه النتيجة للواجهة بأمان
                self.after(0, lambda: self.handle_update_result(latest_version, release_url))
            else:
                self.after(0, lambda: self.reset_update_btn("⚠️ لم يتم العثور على إصدارات منشورة (Releases)"))
        except requests.exceptions.RequestException:
            self.after(0, lambda: self.reset_update_btn("❌ تأكد من اتصالك بالإنترنت"))
        except Exception as e:
            self.after(0, lambda: self.reset_update_btn("❌ حدث خطأ غير متوقع"))

    def handle_update_result(self, latest_version, release_url):
        self.btn_update.configure(text="🔄 التحقق من التحديثات", state="normal")
        
        if latest_version and latest_version != self.current_version:
            ans = messagebox.askyesno("تحديث جديد متوفر! 🎉", 
                                      f"تم العثور على إصدار جديد لبرنامجك!\n\n"
                                      f"الإصدار الحالي: {self.current_version}\n"
                                      f"الإصدار الجديد: {latest_version}\n\n"
                                      f"هل ترغب في الانتقال لصفحة التحميل الآن؟")
            if ans:
                webbrowser.open(release_url)
        else:
            messagebox.showinfo("مُحدَّث", "أنت تستخدم أحدث إصدار من النظام! ✅")

    def reset_update_btn(self, error_msg):
        self.btn_update.configure(text="🔄 التحقق من التحديثات", state="normal")
        messagebox.showwarning("تنبيه التحديث", error_msg)

    # ================= دوال الثيمات والإعدادات =================
    def change_zoom(self, choice, save=True):
        if "100%" in choice: ctk.set_widget_scaling(1.0); ctk.set_window_scaling(1.0)
        elif "115%" in choice: ctk.set_widget_scaling(1.15); ctk.set_window_scaling(1.15)
        elif "130%" in choice: ctk.set_widget_scaling(1.30); ctk.set_window_scaling(1.30)
        if save: self.app_settings["zoom"] = choice; save_settings(self.app_settings)
            
    def change_theme(self, choice, save=True):
        mode = "dark"
        if "نهاري" in choice: mode = "light"
        color = "blue"
        if "أخضر" in choice: color = "green"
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
            style.map('Treeview.Heading', background=[('active', '#3498DB')])
        else:
            style.configure("Treeview", background="#212F3D", foreground="#ECF0F1", rowheight=40, fieldbackground="#212F3D", borderwidth=0, font=font_rows)
            style.configure("Treeview.Heading", background="#2C3E50", foreground="white", font=font_headings, borderwidth=0)
            style.map('Treeview', background=[('selected', '#34495E')], foreground=[('selected', 'white')])
            style.map('Treeview.Heading', background=[('active', '#2C3E50')])

    # ================= دوال التحديث والواجهات =================
    def refresh_notifications(self):
        for widget in self.notifications_frame.winfo_children(): widget.destroy()
        due_list = get_due_installments()
        if not due_list: return
        for item in due_list:
            days = item['days_left']
            if days > 0: status_text = f"مستحق أقساط بعد {days} يوم"
            elif days == 0: status_text = "مستحق أقساط اليوم!"
            else: status_text = f"متأخر عن السداد منذ {abs(days)} يوم!"
            alert_text = f"⚠️ الزبون: {item['full_name']} | الكفيل: {item['guarantor_name']} | {status_text} ({item['next_due_date']})"
            ctk.CTkLabel(self.notifications_frame, text=alert_text, font=("Arial", 14, "bold"), fg_color=("#e74c3c", "#c0392b"), text_color="white", corner_radius=5, padx=15, pady=5).pack(anchor="w", pady=2)

    def refresh_cash_balance(self):
        current_balance = get_cash_balance()
        formatted_balance = f"{current_balance:,.0f} $" 
        self.lbl_balance_value.configure(text=formatted_balance)
        if current_balance < 0: self.lbl_balance_value.configure(text_color="#E74C3C")
        else: self.lbl_balance_value.configure(text_color="#27AE60")
        self.refresh_notifications()

    def clear_main_content(self):
        """تمت إضافة زر التحديث لقائمة الاستثناءات حتى لا يُحذف عند التنقل"""
        for widget in self.main_view.winfo_children():
            if widget not in (self.balance_frame, self.notifications_frame, self.btn_update):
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

if __name__ == "__main__":
    print("System: Starting application...")
    app = MainApp()
    app.mainloop()