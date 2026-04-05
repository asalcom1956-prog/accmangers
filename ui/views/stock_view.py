import customtkinter as ctk
from tkinter import ttk  # نستخدم هذه المكتبة لإنشاء الجداول (DataGrid)
from database.models import get_all_products

class StockView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        # عنوان الشاشة
        self.title_label = ctk.CTkLabel(self, text="إدارة المخزن والجرد", font=("Arial", 24, "bold"))
        self.title_label.pack(pady=20)

        # --- تصميم الجدول (جدول عرض الأجهزة) ليناسب الوضع الليلي ---
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="#2b2b2b",
                        foreground="white",
                        rowheight=35,
                        fieldbackground="#2b2b2b",
                        font=("Arial", 12))
        style.map('Treeview', background=[('selected', '#1f6aa5')])
        style.configure("Treeview.Heading",
                        background="#1f6aa5",
                        foreground="white",
                        font=("Arial", 14, "bold"))

        # إطار يحتوي على الجدول
        self.table_frame = ctk.CTkFrame(self)
        self.table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # أعمدة الجدول
        columns = ("id", "name", "category", "price", "stock")
        self.tree = ttk.Treeview(self.table_frame, columns=columns, show="headings")

        # تسمية الأعمدة
        self.tree.heading("id", text="الرقم")
        self.tree.heading("name", text="اسم الجهاز / الملحق")
        self.tree.heading("category", text="الصنف")
        self.tree.heading("price", text="سعر البيع")
        self.tree.heading("stock", text="الكمية المتوفرة")

        # تحديد عرض الأعمدة ومحاذاة النص
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=300, anchor="e")  # محاذاة لليمين للغة العربية
        self.tree.column("category", width=100, anchor="center")
        self.tree.column("price", width=100, anchor="center")
        self.tree.column("stock", width=100, anchor="center")

        self.tree.pack(fill="both", expand=True)

        # تحميل البيانات من قاعدة البيانات عند فتح الشاشة
        self.load_data()

    def load_data(self):
        """دالة لجلب البيانات من قاعدة البيانات ووضعها في الجدول"""
        # مسح البيانات القديمة أولاً
        for row in self.tree.get_children():
            self.tree.delete(row)

        # جلب المنتجات من قاعدة البيانات
        products = get_all_products()
        for p in products:
            self.tree.insert("", "end", values=(
                p['id'], 
                p['name'], 
                p['category'], 
                f"{p['selling_price']} $", 
                p['stock']
            ))