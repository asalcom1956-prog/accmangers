# ui/views/account_balances_view.py
import customtkinter as ctk
from tkinter import ttk
from database.models import search_accounts

class AccountBalancesView(ctk.CTkFrame):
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

        ctk.CTkLabel(toolbar, text="📊 كشف أرصدة الحسابات الإجمالية (الذمم والديون)", font=("Arial", 20, "bold"), text_color="#3498db").pack(side="right", padx=20, pady=10)

        # 2. منطقة البحث
        search_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        search_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(search_frame, text="🔍 بحث عن حساب:", font=("Arial", 14, "bold")).pack(side="right", padx=10)
        self.entry_search = ctk.CTkEntry(search_frame, width=300, placeholder_text="اكتب اسم الشخص...")
        self.entry_search.pack(side="right")
        self.entry_search.bind("<KeyRelease>", self.on_search_type)

        # 3. إعداد الجدول
        self.setup_table()

        # 4. التذييل (المجاميع الكلية)
        self.setup_footer()

        # 5. تحميل البيانات الافتراضية
        self.load_data("")

    def setup_table(self):
        table_frame = ctk.CTkFrame(self.container)
        table_frame.pack(fill="both", expand=True, pady=5)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white", rowheight=35, fieldbackground="#2b2b2b")
        style.configure("Treeview.Heading", background="#1f6aa5", foreground="white", font=("Arial", 14, "bold"))
        style.map('Treeview', background=[('selected', '#34495e')])

        columns = ("seq", "name", "we_owe", "they_owe", "notes")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("seq", text="ت")
        self.tree.heading("name", text="اسم الشخص / الحساب")
        self.tree.heading("we_owe", text="المبلغ اللي علينا (دائن)")
        self.tree.heading("they_owe", text="المبلغ اللي إلنا (مدين)")
        self.tree.heading("notes", text="الملاحظات")

        self.tree.column("seq", width=50, anchor="center")
        self.tree.column("name", width=300, anchor="e")
        self.tree.column("we_owe", width=150, anchor="center")
        self.tree.column("they_owe", width=150, anchor="center")
        self.tree.column("notes", width=150, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_footer(self):
        footer_frame = ctk.CTkFrame(self.container, fg_color="#1f1f1f", height=80)
        footer_frame.pack(fill="x", pady=10)
        
        # مجموع اللي إلنا (بالأخضر)
        self.lbl_total_they_owe = ctk.CTkLabel(footer_frame, text="مجموع اللي إلنا: 0 $", font=("Arial", 20, "bold"), text_color="#2ecc71")
        self.lbl_total_they_owe.pack(side="right", padx=40, pady=20)

        # مجموع اللي علينا (بالأحمر)
        self.lbl_total_we_owe = ctk.CTkLabel(footer_frame, text="مجموع اللي علينا: 0 $", font=("Arial", 20, "bold"), text_color="#e74c3c")
        self.lbl_total_we_owe.pack(side="left", padx=40, pady=20)

    def on_search_type(self, event):
        search_text = self.entry_search.get()
        self.load_data(search_text)

    def load_data(self, search_text):
        # مسح الجدول القديم
        for row in self.tree.get_children():
            self.tree.delete(row)

        accounts = search_accounts(search_text)
        
        total_we_owe = 0.0
        total_they_owe = 0.0
        
        # عداد خاص للتسلسل حتى ما يصير بي طفرات إذا عبرنا حساب مصفر
        display_idx = 1 

        for acc in accounts:
            bal = acc['balance']
            
            # --- التعديل هنا: إهمال الحسابات المصفرة ---
            if bal == 0:
                continue

            we_owe_str = "-"
            they_owe_str = "-"
            notes = ""

            if bal > 0:
                # نطلبه فلوس (إلنا)
                they_owe_str = f"{bal:,.0f} $"
                total_they_owe += bal
                notes = "نطلبه"
            elif bal < 0:
                # يطلبنا فلوس (علينا)
                we_owe_str = f"{abs(bal):,.0f} $"
                total_we_owe += abs(bal)
                notes = "يطلبنا"

            self.tree.insert("", "end", values=(
                display_idx,
                acc['full_name'],
                we_owe_str,
                they_owe_str,
                notes
            ))
            
            display_idx += 1 # زيادة العداد للسطر القادم

        # تحديث المجاميع الكلية في الأسفل
        self.lbl_total_they_owe.configure(text=f"إجمالي المبالغ اللي إلنا (الديون): {total_they_owe:,.0f} $")
        self.lbl_total_we_owe.configure(text=f"إجمالي المبالغ اللي علينا (المطلوبات): {total_we_owe:,.0f} $")