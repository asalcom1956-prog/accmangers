# ui/views/inventory_audit_view.py
import customtkinter as ctk
from tkinter import ttk
from database.models import get_inventory_audit

class InventoryAuditView(ctk.CTkFrame):
    def __init__(self, master, go_back_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.go_back_callback = go_back_callback
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        # 1. شريط الأدوات
        toolbar = ctk.CTkFrame(self.container, height=50, fg_color=("gray85", "#2b2b2b"))
        toolbar.pack(fill="x", pady=(0, 10))
        self.btn_back = ctk.CTkButton(toolbar, text="🔙 رجوع للقائمة", width=100, command=self.go_back_callback, fg_color="#c0392b", hover_color="#922b21", text_color="white")
        self.btn_back.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(toolbar, text="📦 جرد المستودع الشامل", font=("Arial", 20, "bold"), text_color=("#d35400", "#f1c40f")).pack(side="right", padx=20, pady=10)

        # 2. منطقة البحث
        search_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        search_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(search_frame, text="🔍 بحث عن مادة:", font=("Arial", 14, "bold")).pack(side="right", padx=10)
        self.entry_search = ctk.CTkEntry(search_frame, width=300, placeholder_text="اكتب اسم المادة...")
        self.entry_search.pack(side="right")
        self.entry_search.bind("<KeyRelease>", self.on_search_type)

        # 3. الجدول
        self.setup_table()

        # 4. التذييل
        self.setup_footer()

        # 5. تحميل البيانات
        self.load_data("")

    def setup_table(self):
        table_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, pady=5)

        # الستايلات تعتمد على الملف الرئيسي الذكي
        columns = ("seq", "name", "category", "bought", "sold", "stock", "avg_cost", "value")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("seq", text="ت")
        self.tree.heading("name", text="اسم المادة")
        self.tree.heading("category", text="الصنف")
        self.tree.heading("bought", text="المُشترى")
        self.tree.heading("sold", text="المُباع")
        self.tree.heading("stock", text="الرصيد الفعلي")
        self.tree.heading("avg_cost", text="متوسط التكلفة")
        self.tree.heading("value", text="قيمة الرصيد الكلية")

        self.tree.column("seq", width=40, anchor="center")
        self.tree.column("name", width=250, anchor="e")
        self.tree.column("category", width=80, anchor="center")
        self.tree.column("bought", width=80, anchor="center")
        self.tree.column("sold", width=80, anchor="center")
        self.tree.column("stock", width=100, anchor="center")
        self.tree.column("avg_cost", width=120, anchor="center")
        self.tree.column("value", width=150, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_footer(self):
        footer_frame = ctk.CTkFrame(self.container, fg_color=("gray85", "#1f1f1f"), height=80)
        footer_frame.pack(fill="x", pady=10)
        
        self.lbl_total_inventory_value = ctk.CTkLabel(footer_frame, text="إجمالي رأس المال في المستودع: 0 $", font=("Arial", 22, "bold"), text_color=("#d35400", "#f1c40f"))
        self.lbl_total_inventory_value.pack(side="right", padx=40, pady=20)

    def on_search_type(self, event):
        search_text = self.entry_search.get()
        self.load_data(search_text)

    def load_data(self, search_text):
        for row in self.tree.get_children():
            self.tree.delete(row)

        products = get_inventory_audit(search_text)
        
        total_inventory_value = 0.0
        display_idx = 1 # عداد التسلسل

        for prod in products:
            # --- التعديل هنا: إخفاء المادة إذا كان رصيدها صفر ---
            if prod['stock'] == 0:
                continue

            # حساب القيمة الإجمالية لكل مادة بناءً على المتبقي * الكلفة المتوسطة
            stock_value = prod['stock'] * prod['cost_price']
            total_inventory_value += stock_value

            self.tree.insert("", "end", values=(
                display_idx,
                prod['name'],
                prod['category'],
                prod['total_bought'],
                prod['total_sold'],
                prod['stock'],
                f"{prod['cost_price']:,.2f} $",
                f"{stock_value:,.2f} $"
            ))
            
            display_idx += 1 # زيادة العداد للمادة القادمة

        self.lbl_total_inventory_value.configure(text=f"إجمالي رأس المال (تكلفة البضاعة المتبقية): {total_inventory_value:,.2f} $")