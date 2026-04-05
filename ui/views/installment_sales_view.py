# ui/views/installment_sales_view.py
import customtkinter as ctk
from tkinter import ttk
from datetime import datetime
from database.models import (search_accounts, add_account, search_products, 
                             save_installment_sales_transaction)

class InstallmentSalesView(ctk.CTkFrame):
    def __init__(self, master, go_back_callback, refresh_balance_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.go_back_callback = go_back_callback
        self.refresh_balance_callback = refresh_balance_callback
        self.selected_account_id = None
        self.selected_account_name = ""
        self.invoice_items = []
        self.grand_total = 0.0
        self.current_invoice_number = f"INS-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        self.setup_toolbar()
        self.content_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, pady=10)

        self.show_step_1_account_selection()

    def setup_toolbar(self):
        toolbar = ctk.CTkFrame(self.container, height=50, fg_color=("gray85", "#2b2b2b"))
        toolbar.pack(fill="x", pady=(0, 10))
        self.btn_back = ctk.CTkButton(toolbar, text="🔙 رجوع للقائمة", width=100, command=self.go_back_callback, fg_color="#c0392b", hover_color="#922b21", text_color="white")
        self.btn_back.pack(side="left", padx=10, pady=10)
        ctk.CTkLabel(toolbar, text="مبيع أقساط ⏳", font=("Arial", 20, "bold"), text_color=("#c0392b", "#e74c3c")).pack(side="right", padx=20, pady=10)

    def clear_content(self):
        for widget in self.content_frame.winfo_children(): widget.destroy()

    def show_step_1_account_selection(self):
        self.clear_content()
        ctk.CTkLabel(self.content_frame, text="الخطوة 1: اختيار الزبون (المقسط)", font=("Arial", 24, "bold"), text_color=("#c0392b", "#e74c3c")).pack(pady=20)
        self.entry_search = ctk.CTkEntry(self.content_frame, placeholder_text="اكتب اسم الزبون للبحث...", width=400, font=("Arial", 16))
        self.entry_search.pack(pady=10)
        self.entry_search.bind("<KeyRelease>", self.on_account_search_type)
        self.results_frame = ctk.CTkScrollableFrame(self.content_frame, width=400, height=150, fg_color=("gray90", "#1e1e1e"))
        self.results_frame.pack(pady=10)
        self.new_account_frame = ctk.CTkFrame(self.content_frame, width=400, fg_color=("gray85", "#2b2b2b"))
        self.load_accounts_list("")

    def on_account_search_type(self, event): self.load_accounts_list(self.entry_search.get())

    def load_accounts_list(self, search_text):
        for widget in self.results_frame.winfo_children(): widget.destroy()
        results = search_accounts(search_text)
        if results:
            self.new_account_frame.pack_forget()
            for acc in results:
                btn = ctk.CTkButton(self.results_frame, text=acc['full_name'], command=lambda id=acc['id'], name=acc['full_name']: self.select_account(id, name), fg_color=("#e74c3c", "#c0392b"), text_color="white", hover_color=("#c0392b", "#922b21"))
                btn.pack(fill="x", pady=5, padx=5)
        else:
            if len(search_text) > 0: self.show_add_new_account_form(search_text)
            else: self.new_account_frame.pack_forget()

    def show_add_new_account_form(self, search_text):
        self.new_account_frame.pack(pady=10, fill="x", padx=200)
        for widget in self.new_account_frame.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.new_account_frame, text="⚠️ بطاقة زبون أقساط جديدة:", text_color=("#c0392b", "#e74c3c")).pack(pady=5)
        self.new_name = ctk.CTkEntry(self.new_account_frame, width=300)
        self.new_name.insert(0, search_text)
        self.new_name.pack(pady=5)
        self.new_phone = ctk.CTkEntry(self.new_account_frame, width=300, placeholder_text="رقم الهاتف")
        self.new_phone.pack(pady=5)
        self.new_address = ctk.CTkEntry(self.new_account_frame, width=300, placeholder_text="العنوان الكامل")
        self.new_address.pack(pady=5)
        ctk.CTkButton(self.new_account_frame, text="حفظ ومتابعة", fg_color=("#c0392b", "#e74c3c"), text_color="white", command=self.save_new_account).pack(pady=10)

    def save_new_account(self):
        success, acc_id = add_account(self.new_name.get(), self.new_phone.get(), self.new_address.get())
        if success: self.select_account(acc_id, self.new_name.get())

    def select_account(self, acc_id, acc_name):
        self.selected_account_id = acc_id
        self.selected_account_name = acc_name
        self.show_step_2_invoice_details()

    def show_step_2_invoice_details(self):
        self.clear_content()
        header_frame = ctk.CTkFrame(self.content_frame, fg_color=("gray85", "#2b2b2b"))
        header_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(header_frame, text=f"فاتورة أقساط | الزبون: {self.selected_account_name}", font=("Arial", 18, "bold"), text_color=("#c0392b", "#e74c3c")).pack(pady=5)
        
        info_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkLabel(info_frame, text="تاريخ القسط الأول (YYYY-MM-DD):").grid(row=0, column=3, padx=10)
        next_month = datetime.now().month + 1
        y = datetime.now().year if next_month <= 12 else datetime.now().year + 1
        m = next_month if next_month <= 12 else 1
        default_date = f"{y}-{m:02d}-01"
        self.entry_due_date = ctk.CTkEntry(info_frame, width=120)
        self.entry_due_date.insert(0, default_date)
        self.entry_due_date.grid(row=0, column=2, padx=10)

        ctk.CTkLabel(info_frame, text="اسم الكفيل:").grid(row=0, column=1, padx=10)
        self.entry_guarantor = ctk.CTkEntry(info_frame, width=200, placeholder_text="الاسم الثلاثي للكفيل")
        self.entry_guarantor.grid(row=0, column=0, padx=10)
        
        ctk.CTkLabel(info_frame, text="رقم الفاتورة:").grid(row=1, column=3, padx=10, pady=10)
        ctk.CTkLabel(info_frame, text=self.current_invoice_number, font=("Arial", 12, "bold")).grid(row=1, column=2, padx=10, pady=10)

        ctk.CTkLabel(info_frame, text="طريقة الدفع:").grid(row=1, column=1, padx=10, pady=10)
        ctk.CTkLabel(info_frame, text="آجل (أقساط) حصراً", font=("Arial", 14, "bold"), text_color="#e74c3c").grid(row=1, column=0, padx=10, pady=10)

        self.search_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.search_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(self.search_frame, text="🔍 البحث عن المادة:", font=("Arial", 14, "bold")).pack(side="right", padx=10)
        self.entry_item_search = ctk.CTkEntry(self.search_frame, width=350, placeholder_text="اكتب اسم المادة المتوفرة...")
        self.entry_item_search.pack(side="right")
        self.entry_item_search.bind("<KeyRelease>", self.on_item_search_type)

        self.dynamic_item_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.dynamic_item_frame.pack(fill="x", pady=5)
        self.load_products_list("")

        self.setup_invoice_table()

        action_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        action_frame.pack(fill="x", padx=20)
        self.btn_remove_item = ctk.CTkButton(action_frame, text="🗑️ حذف المادة المحددة", width=150, fg_color="#c0392b", hover_color="#922b21", text_color="white", command=self.remove_selected_item)
        self.btn_remove_item.pack(side="right", pady=5)

        footer_frame = ctk.CTkFrame(self.content_frame, fg_color=("gray85", "#1f1f1f"), height=60)
        footer_frame.pack(fill="x", pady=10)
        self.lbl_grand_total = ctk.CTkLabel(footer_frame, text=f"المجموع الكلي: {self.grand_total} $", font=("Arial", 20, "bold"), text_color=("#c0392b", "#e74c3c"))
        self.lbl_grand_total.pack(side="right", padx=30, pady=15)

        self.btn_save_invoice = ctk.CTkButton(footer_frame, text="💾 حفظ فاتورة الأقساط", font=("Arial", 16, "bold"), height=40, fg_color=("#c0392b", "#e74c3c"), text_color="white", command=self.save_full_invoice)
        self.btn_save_invoice.pack(side="left", padx=30, pady=10)

    def on_item_search_type(self, event): self.load_products_list(self.entry_item_search.get())

    def load_products_list(self, search_text):
        for widget in self.dynamic_item_frame.winfo_children(): widget.destroy()
        results = search_products(search_text)
        if results:
            tree_frame = ctk.CTkFrame(self.dynamic_item_frame, fg_color="transparent")
            tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
            columns = ("category", "price", "stock", "name")
            search_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=5)
            search_tree.heading("category", text="الصنف")
            search_tree.heading("price", text="سعر المبيع")
            search_tree.heading("stock", text="العدد")
            search_tree.heading("name", text="اسم المادة")
            search_tree.column("category", width=100, anchor="center")
            search_tree.column("price", width=100, anchor="center")
            search_tree.column("stock", width=80, anchor="center")
            search_tree.column("name", width=300, anchor="e")
            scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=search_tree.yview)
            search_tree.configure(yscrollcommand=scrollbar.set)
            search_tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            for p in results: search_tree.insert("", "end", values=(p['category'], f"{p['selling_price']} $", p['stock'], p['name']), tags=(str(p['id']),))
            def on_select(event):
                selected = search_tree.selection()
                if selected:
                    prod_id = int(search_tree.item(selected[0], "tags")[0])
                    prod = next((p for p in results if p['id'] == prod_id), None)
                    if prod: self.show_add_to_cart_form(prod)
            search_tree.bind("<ButtonRelease-1>", on_select)

    def show_add_to_cart_form(self, product):
        for widget in self.dynamic_item_frame.winfo_children(): widget.destroy()
        self.current_selected_product = product
        info_bar = ctk.CTkFrame(self.dynamic_item_frame, fg_color=("#c0392b", "#e74c3c"), corner_radius=8, height=40)
        info_bar.pack(fill="x", padx=10, pady=(10, 15))
        ctk.CTkLabel(info_bar, text=f"متوسط الكلفة: {product['cost_price']:,.0f} $", font=("Arial", 14, "bold"), text_color="white").pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(info_bar, text=f"المتوفر: {product['stock']}", font=("Arial", 14, "bold"), text_color="white").pack(side="left", padx=20, pady=8)
        ctk.CTkLabel(info_bar, text=product['name'], font=("Arial", 14, "bold"), text_color="white").pack(side="right", padx=20, pady=8)

        input_frame = ctk.CTkFrame(self.dynamic_item_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(input_frame, text="➕ إدراج", width=150, fg_color="#27ae60", text_color="white", font=("Arial", 14, "bold"), command=self.add_item_to_table).pack(side="left", padx=20)
        self.entry_sell_price = ctk.CTkEntry(input_frame, width=100, font=("Arial", 14))
        self.entry_sell_price.insert(0, str(product['selling_price']))
        self.entry_sell_price.pack(side="left", padx=5)
        ctk.CTkLabel(input_frame, text="السعر:", font=("Arial", 14, "bold")).pack(side="left", padx=5)
        self.entry_qty = ctk.CTkEntry(input_frame, width=80, font=("Arial", 14))
        self.entry_qty.insert(0, "1")
        self.entry_qty.pack(side="left", padx=5)
        ctk.CTkLabel(input_frame, text="الكمية:", font=("Arial", 14, "bold")).pack(side="left", padx=5)

    def setup_invoice_table(self):
        self.table_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True, pady=5)
        columns = ("name", "qty", "price", "total")
        self.tree = ttk.Treeview(self.table_frame, columns=columns, show="headings")
        self.tree.heading("name", text="اسم المادة")
        self.tree.heading("qty", text="العدد")
        self.tree.heading("price", text="سعر البيع")
        self.tree.heading("total", text="الإجمالي")
        self.tree.column("name", width=300, anchor="e")
        self.tree.column("qty", width=100, anchor="center")
        self.tree.column("price", width=100, anchor="center")
        self.tree.column("total", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True)

    def add_item_to_table(self):
        try:
            qty = int(self.entry_qty.get())
            price = float(self.entry_sell_price.get())
            if qty <= 0 or price < 0 or qty > self.current_selected_product['stock']: return
            total = qty * price
            item = {'product_id': self.current_selected_product['id'], 'name': self.current_selected_product['name'], 'qty': qty, 'price': price, 'total': total}
            self.invoice_items.append(item)
            self.tree.insert("", "end", values=(item['name'], item['qty'], item['price'], item['total']))
            self.grand_total += total
            self.lbl_grand_total.configure(text=f"المجموع الكلي: {self.grand_total} $")
            self.entry_item_search.delete(0, 'end')
            self.load_products_list("")
        except ValueError: pass

    def remove_selected_item(self):
        selected = self.tree.selection()
        if not selected: return
        idx = self.tree.index(selected[0])
        self.grand_total -= self.invoice_items.pop(idx)['total']
        self.lbl_grand_total.configure(text=f"المجموع الكلي: {self.grand_total} $")
        self.tree.delete(selected[0])

    def save_full_invoice(self):
        if not self.invoice_items: return
        guarantor = self.entry_guarantor.get()
        due_date = self.entry_due_date.get()
        if not due_date: return
        
        success, msg = save_installment_sales_transaction(
            self.current_invoice_number, self.selected_account_id, 
            datetime.now().strftime('%Y-%m-%d %H:%M'), self.grand_total, 
            self.invoice_items, guarantor, due_date
        )
        if success:
            self.invoice_items = []
            self.grand_total = 0.0
            self.show_step_1_account_selection()
            self.refresh_balance_callback()