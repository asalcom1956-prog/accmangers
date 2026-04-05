# ui/views/financial_transactions_view.py
import customtkinter as ctk
from tkinter import ttk
from database.models import search_accounts, add_account, add_financial_transaction, get_recent_financial_transactions

class FinancialTransactionsView(ctk.CTkFrame):
    def __init__(self, master, go_back_callback, refresh_balance_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.go_back_callback = go_back_callback
        self.refresh_balance_callback = refresh_balance_callback
        self.selected_account_id = None
        self.selected_account_name = ""
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        # شريط علوي للرجوع
        toolbar = ctk.CTkFrame(self.container, height=50, fg_color="#2b2b2b")
        toolbar.pack(fill="x", pady=(0, 10))
        self.btn_back = ctk.CTkButton(toolbar, text="🔙 رجوع للقائمة", width=100, command=self.go_back_callback, fg_color="#c0392b", hover_color="#922b21")
        self.btn_back.pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(toolbar, text="💵 سندات القبض والدفع", font=("Arial", 20, "bold"), text_color="#f39c12").pack(side="right", padx=20, pady=10)

        self.content_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, pady=10)

        self.show_step_1_account_selection()

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_step_1_account_selection(self):
        self.clear_content()
        lbl_title = ctk.CTkLabel(self.content_frame, text="الخطوة 1: اختيار الشخص (زبون أو مورد)", font=("Arial", 24, "bold"), text_color="#f39c12")
        lbl_title.pack(pady=20)

        self.entry_search = ctk.CTkEntry(self.content_frame, placeholder_text="اكتب اسم الشخص للبحث...", width=400, font=("Arial", 16))
        self.entry_search.pack(pady=10)
        self.entry_search.bind("<KeyRelease>", self.on_account_search_type)

        self.results_frame = ctk.CTkScrollableFrame(self.content_frame, width=400, height=200)
        self.results_frame.pack(pady=10)

        self.load_accounts_list("")

    def on_account_search_type(self, event):
        search_text = self.entry_search.get()
        self.load_accounts_list(search_text)

    def load_accounts_list(self, search_text):
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        results = search_accounts(search_text)
        
        if results:
            for acc in results:
                btn = ctk.CTkButton(self.results_frame, text=acc['full_name'], 
                                    command=lambda id=acc['id'], name=acc['full_name']: self.show_step_2_transaction_form(id, name),
                                    fg_color="transparent", border_width=1, hover_color="#f39c12")
                btn.pack(fill="x", pady=2, padx=5)
        else:
            if len(search_text) > 0:
                ctk.CTkLabel(self.results_frame, text="❌ الشخص غير موجود. أنشئ حسابه أولاً من المبيعات أو المشتريات.", text_color="#e74c3c").pack(pady=20)

    def show_step_2_transaction_form(self, acc_id, acc_name):
        self.clear_content()
        self.selected_account_id = acc_id
        self.selected_account_name = acc_name

        header = ctk.CTkFrame(self.content_frame, fg_color="#2b2b2b")
        header.pack(fill="x", pady=10)
        ctk.CTkLabel(header, text=f"تنظيم سند مالي لـ: {self.selected_account_name}", font=("Arial", 18, "bold"), text_color="#f39c12").pack(pady=15)

        form_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        form_frame.pack(pady=20)

        ctk.CTkLabel(form_frame, text="نوع السند:", font=("Arial", 14, "bold")).grid(row=0, column=3, padx=10, pady=10)
        self.trans_type = ctk.CTkComboBox(form_frame, values=["قبض (استلام نقد من الشخص)", "دفع (تسديد نقد للشخص)"], width=200)
        self.trans_type.grid(row=0, column=2, padx=10, pady=10)

        ctk.CTkLabel(form_frame, text="المبلغ ($):", font=("Arial", 14, "bold")).grid(row=0, column=1, padx=10, pady=10)
        self.entry_amount = ctk.CTkEntry(form_frame, width=150)
        self.entry_amount.grid(row=0, column=0, padx=10, pady=10)

        ctk.CTkLabel(form_frame, text="الملاحظات/البيان:", font=("Arial", 14, "bold")).grid(row=1, column=3, padx=10, pady=10)
        self.entry_notes = ctk.CTkEntry(form_frame, width=470, placeholder_text="مثال: تسديد دفعة من الحساب القديم...")
        self.entry_notes.grid(row=1, column=0, columnspan=3, padx=10, pady=10, sticky="e")

        btn_save = ctk.CTkButton(self.content_frame, text="💾 حفظ السند وتحديث الصندوق", font=("Arial", 16, "bold"), fg_color="#27ae60", hover_color="#1e8449", command=self.save_transaction)
        btn_save.pack(pady=20)

        self.setup_recent_table()

    def setup_recent_table(self):
        ctk.CTkLabel(self.content_frame, text="آخر السندات المالية المنظمة:", font=("Arial", 14, "bold")).pack(anchor="e", padx=20, pady=5)
        
        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white", rowheight=30, fieldbackground="#2b2b2b")
        style.configure("Treeview.Heading", background="#f39c12", foreground="black", font=("Arial", 12, "bold"))
        
        columns = ("seq", "type", "amount", "person", "date", "notes")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("seq", text="رقم السند")
        self.tree.heading("type", text="النوع")
        self.tree.heading("amount", text="المبلغ")
        self.tree.heading("person", text="الشخص")
        self.tree.heading("date", text="التاريخ")
        self.tree.heading("notes", text="الملاحظات")

        self.tree.column("seq", width=80, anchor="center")
        self.tree.column("type", width=80, anchor="center")
        self.tree.column("amount", width=120, anchor="center")
        self.tree.column("person", width=200, anchor="e")
        self.tree.column("date", width=150, anchor="center")
        self.tree.column("notes", width=250, anchor="e")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.load_recent_transactions()

    def load_recent_transactions(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        records = get_recent_financial_transactions()
        for r in records:
            self.tree.insert("", "end", values=(f"TRX-{r['id']}", r['trans_type'], f"{r['amount']:,.0f} $", r['full_name'], r['trans_date'][:16], r['notes']))

    def save_transaction(self):
        self.entry_amount.configure(text_color="white")
        try:
            amount = float(self.entry_amount.get())
            # الجدار الناري: منع الصفر والسالب
            if amount <= 0:
                print("System Warning: Transaction amount must be greater than zero.")
                self.entry_amount.configure(text_color="#e74c3c")
                return
                
            t_type = "قبض" if "قبض" in self.trans_type.get() else "دفع"
            notes = self.entry_notes.get()

            success, msg = add_financial_transaction(t_type, self.selected_account_id, amount, notes)
            if success:
                self.entry_amount.delete(0, 'end')
                self.entry_notes.delete(0, 'end')
                self.load_recent_transactions()
                self.refresh_balance_callback() # تحديث فوري للصندوق الرئيسي
            else:
                print(f"System Error: {msg}")

        except ValueError:
            print("System Error: Invalid amount entered.")
            self.entry_amount.configure(text_color="#e74c3c")