# ui/views/account_statement_view.py
import customtkinter as ctk
from tkinter import ttk
from database.models import search_accounts, get_account_by_id, get_account_statement

class AccountStatementView(ctk.CTkFrame):
    def __init__(self, master, go_back_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.go_back_callback = go_back_callback
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        toolbar = ctk.CTkFrame(self.container, height=50, fg_color="#2b2b2b")
        toolbar.pack(fill="x", pady=(0, 10))
        self.btn_back = ctk.CTkButton(toolbar, text="🔙 رجوع للقائمة", width=100, command=self.go_back_callback, fg_color="#c0392b", hover_color="#922b21")
        self.btn_back.pack(side="left", padx=10, pady=10)

        self.content_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, pady=10)

        self.show_step_1_account_selection()

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_step_1_account_selection(self):
        self.clear_content()
        lbl_title = ctk.CTkLabel(self.content_frame, text="🔍 كشف حساب: اختيار الزبون / المورد", font=("Arial", 24, "bold"), text_color="#f39c12")
        lbl_title.pack(pady=20)

        self.entry_search = ctk.CTkEntry(self.content_frame, placeholder_text="اكتب اسم الحساب للبحث...", width=400, font=("Arial", 16))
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
                                    command=lambda id=acc['id'], name=acc['full_name']: self.show_statement_details(id, name),
                                    fg_color="transparent", border_width=1, hover_color="#f39c12")
                btn.pack(fill="x", pady=2, padx=5)

    def show_statement_details(self, account_id, account_name):
        self.clear_content()
        account_data = get_account_by_id(account_id)
        statement_data = get_account_statement(account_id)
        final_balance = account_data['balance']

        balance_text = "مُصَفَّر (0)"
        balance_color = "white"
        if final_balance > 0:
            balance_text = f"نطلبه (مدين): {final_balance:,.0f} $"
            balance_color = "#2ecc71"
        elif final_balance < 0:
            balance_text = f"يطلبنا (دائن): {abs(final_balance):,.0f} $"
            balance_color = "#e74c3c"

        header_frame = ctk.CTkFrame(self.content_frame, fg_color="#2b2b2b", corner_radius=10)
        header_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(header_frame, text=f"📄 كشف حساب: {account_name}", font=("Arial", 22, "bold"), text_color="#f39c12").pack(side="right", padx=20, pady=20)
        ctk.CTkLabel(header_frame, text=f"الرصيد النهائي الحالي: {balance_text}", font=("Arial", 18, "bold"), text_color=balance_color).pack(side="left", padx=20, pady=20)

        table_frame = ctk.CTkFrame(self.content_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#1e1e1e", foreground="white", rowheight=35, fieldbackground="#1e1e1e")
        style.configure("Treeview.Heading", background="#f39c12", foreground="black", font=("Arial", 12, "bold"))
        
        columns = ("seq", "date", "type", "payment", "item", "qty", "price", "bal_before", "bal_after")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        tree.heading("seq", text="ت")
        tree.heading("date", text="التاريخ")
        tree.heading("type", text="الحركة")
        tree.heading("payment", text="طريقة الدفع")
        tree.heading("item", text="البيان/المادة")
        tree.heading("qty", text="الكمية")
        tree.heading("price", text="السعر/المبلغ")
        tree.heading("bal_before", text="الرصيد قبل")
        tree.heading("bal_after", text="الرصيد بعد")

        tree.column("seq", width=40, anchor="center")
        tree.column("date", width=150, anchor="center")
        tree.column("type", width=80, anchor="center")
        tree.column("payment", width=100, anchor="center")
        tree.column("item", width=250, anchor="e")
        tree.column("qty", width=60, anchor="center")
        tree.column("price", width=100, anchor="center")
        tree.column("bal_before", width=120, anchor="center")
        tree.column("bal_after", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        running_balance = 0.0
        current_invoice = None
        balance_before = 0.0
        balance_after = 0.0

        for idx, row in enumerate(statement_data):
            if current_invoice != row['invoice_number']:
                balance_before = running_balance
                
                # التحديث الجديد للتعرف على سندات القبض والدفع
                if row['payment_method'] == 'سند مالي':
                    if row['invoice_type'] == 'قبض':
                        running_balance -= row['invoice_total'] # دفعولنا، الدين قل
                    elif row['invoice_type'] == 'دفع':
                        running_balance += row['invoice_total'] # دفعنالهم، الدين زاد لصالحهم
                elif "آجل" in row['payment_method']:
                    if row['invoice_type'] == 'مبيع':
                        running_balance += row['invoice_total']
                    elif row['invoice_type'] == 'شراء':
                        running_balance -= row['invoice_total']
                        
                balance_after = running_balance
                current_invoice = row['invoice_number']

            tree.insert("", "end", values=(
                idx + 1,
                row['invoice_date'][:16],
                row['invoice_type'],
                row['payment_method'],
                row['product_name'],
                row['quantity'],
                f"{row['price']} $",
                f"{balance_before:,.0f} $",
                f"{balance_after:,.0f} $"
            ))