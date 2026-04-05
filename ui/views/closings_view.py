# ui/views/closings_view.py
import customtkinter as ctk
from tkinter import ttk
from database.models import get_profits_report

class ClosingsView(ctk.CTkFrame):
    def __init__(self, master, go_back_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.go_back_callback = go_back_callback
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        # 1. شريط الأدوات العلوي
        toolbar = ctk.CTkFrame(self.container, height=50, fg_color="#2b2b2b")
        toolbar.pack(fill="x", pady=(0, 10))
        self.btn_back = ctk.CTkButton(toolbar, text="🔙 رجوع للقائمة", width=100, command=self.go_back_callback, fg_color="#c0392b", hover_color="#922b21")
        self.btn_back.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(toolbar, text="💰 الختاميات وصافي الأرباح", font=("Arial", 20, "bold"), text_color="#2ecc71").pack(side="right", padx=20, pady=10)

        # 2. منطقة البحث
        search_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        search_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(search_frame, text="🔍 بحث عن مادة:", font=("Arial", 14, "bold")).pack(side="right", padx=10)
        self.entry_search = ctk.CTkEntry(search_frame, width=300, placeholder_text="اكتب اسم المادة...")
        self.entry_search.pack(side="right")
        self.entry_search.bind("<KeyRelease>", self.on_search_type)

        # 3. إعداد الجدول
        self.setup_table()

        # 4. التذييل (مجاميع المبيعات والتكلفة والأرباح)
        self.setup_footer()

        # 5. تحميل البيانات
        self.load_data("")

    def setup_table(self):
        table_frame = ctk.CTkFrame(self.container)
        table_frame.pack(fill="both", expand=True, pady=5)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white", rowheight=35, fieldbackground="#2b2b2b")
        style.configure("Treeview.Heading", background="#2ecc71", foreground="black", font=("Arial", 14, "bold"))
        style.map('Treeview', background=[('selected', '#27ae60')])

        columns = ("seq", "name", "category", "qty_sold", "avg_cost", "total_revenue", "total_cost", "net_profit")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("seq", text="ت")
        self.tree.heading("name", text="اسم المادة")
        self.tree.heading("category", text="الصنف")
        self.tree.heading("qty_sold", text="الكمية المباعة")
        self.tree.heading("avg_cost", text="متوسط التكلفة")
        self.tree.heading("total_revenue", text="إجمالي المبيعات")
        self.tree.heading("total_cost", text="إجمالي التكلفة")
        self.tree.heading("net_profit", text="صافي الربح")

        self.tree.column("seq", width=40, anchor="center")
        self.tree.column("name", width=250, anchor="e")
        self.tree.column("category", width=80, anchor="center")
        self.tree.column("qty_sold", width=80, anchor="center")
        self.tree.column("avg_cost", width=100, anchor="center")
        self.tree.column("total_revenue", width=120, anchor="center")
        self.tree.column("total_cost", width=120, anchor="center")
        self.tree.column("net_profit", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_footer(self):
        footer_frame = ctk.CTkFrame(self.container, fg_color="#1f1f1f", height=80)
        footer_frame.pack(fill="x", pady=10)
        
        self.lbl_grand_net_profit = ctk.CTkLabel(footer_frame, text="صافي الربح الكلي: 0 $", font=("Arial", 22, "bold"), text_color="#2ecc71")
        self.lbl_grand_net_profit.pack(side="left", padx=40, pady=20)
        
        self.lbl_grand_total_revenue = ctk.CTkLabel(footer_frame, text="إجمالي المبيعات: 0 $", font=("Arial", 18, "bold"), text_color="white")
        self.lbl_grand_total_revenue.pack(side="right", padx=20, pady=20)

        self.lbl_grand_total_cost = ctk.CTkLabel(footer_frame, text="إجمالي التكلفة: 0 $", font=("Arial", 18, "bold"), text_color="#e74c3c")
        self.lbl_grand_total_cost.pack(side="right", padx=20, pady=20)

    def on_search_type(self, event):
        search_text = self.entry_search.get()
        self.load_data(search_text)

    def load_data(self, search_text):
        for row in self.tree.get_children():
            self.tree.delete(row)

        report_data = get_profits_report(search_text)
        
        grand_total_revenue = 0.0
        grand_total_cost = 0.0
        grand_net_profit = 0.0

        for idx, row in enumerate(report_data):
            qty_sold = row['qty_sold']
            avg_cost = row['avg_cost']
            total_revenue = row['total_revenue']
            
            # المعادلة الذهبية (التكلفة الكلية للمباع = الكمية × متوسط الكلفة)
            total_cost = qty_sold * avg_cost
            net_profit = total_revenue - total_cost

            grand_total_revenue += total_revenue
            grand_total_cost += total_cost
            grand_net_profit += net_profit

            self.tree.insert("", "end", values=(
                idx + 1,
                row['name'],
                row['category'],
                qty_sold,
                f"{avg_cost:,.2f} $",
                f"{total_revenue:,.2f} $",
                f"{total_cost:,.2f} $",
                f"{net_profit:,.2f} $"
            ))

        self.lbl_grand_total_revenue.configure(text=f"إجمالي المبيعات: {grand_total_revenue:,.2f} $")
        self.lbl_grand_total_cost.configure(text=f"إجمالي التكلفة: {grand_total_cost:,.2f} $")
        self.lbl_grand_net_profit.configure(text=f"صافي الربح الكلي للمحل: {grand_net_profit:,.2f} $")