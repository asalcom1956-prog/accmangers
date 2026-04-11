# ui/views/purchase_view.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
from database.models import (search_accounts, add_account, search_products, add_product, 
                             save_purchase_transaction, get_all_purchase_invoices_headers, 
                             get_purchase_invoice_items_by_id, delete_purchase_transaction,
                             update_purchase_transaction)

class PurchaseView(ctk.CTkFrame):
    def __init__(self, master, go_back_callback, refresh_balance_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.go_back_callback = go_back_callback
        self.refresh_balance_callback = refresh_balance_callback
        self.selected_account_id = None
        self.selected_account_name = ""
        self.invoice_items = []
        self.grand_total = 0.0
        self.current_invoice_number = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.all_invoices = []
        self.current_invoice_index = -1
        self.view_mode = False 
        self.edit_mode = False 
        
        # الحاوية الرئيسية
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        # 1. شريط الأزرار العلوي (ثابت في الأعلى)
        self.setup_toolbar()
        
        # 2. منطقة المحتوى (ستحتوي على الخطوات)
        self.content_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)

        self.refresh_invoices_list()
        self.show_step_1_account_selection()

    def setup_toolbar(self):
        toolbar = ctk.CTkFrame(self.container, height=50, fg_color=("gray85", "#2b2b2b"))
        toolbar.pack(side="top", fill="x", pady=(0, 10))
        
        self.btn_back = ctk.CTkButton(toolbar, text="🔙 رجوع للقائمة", width=100, command=self.go_back_callback, fg_color="#c0392b", hover_color="#922b21", text_color="white")
        self.btn_back.pack(side="left", padx=10, pady=10)
        self.btn_new = ctk.CTkButton(toolbar, text="📄 جديد", width=80, command=self.prepare_new_invoice, fg_color="#27ae60", hover_color="#1e8449", text_color="white")
        self.btn_new.pack(side="left", padx=5, pady=10)
        self.btn_edit = ctk.CTkButton(toolbar, text="✏️ تعديل", width=80, command=self.enable_edit_mode, fg_color="#f39c12", hover_color="#d68910", text_color="white", state="disabled")
        self.btn_edit.pack(side="left", padx=5, pady=10)
        self.btn_delete = ctk.CTkButton(toolbar, text="🗑️ حذف الفاتورة", width=80, command=self.delete_invoice, fg_color="#c0392b", hover_color="#922b21", text_color="white", state="disabled")
        self.btn_delete.pack(side="left", padx=5, pady=10)
        
        self.btn_last = ctk.CTkButton(toolbar, text=">| الأخير", width=60, command=self.go_to_last)
        self.btn_last.pack(side="right", padx=5, pady=10)
        self.btn_next = ctk.CTkButton(toolbar, text="> التالي", width=60, command=self.go_to_next)
        self.btn_next.pack(side="right", padx=5, pady=10)
        self.lbl_nav_status = ctk.CTkLabel(toolbar, text="جديد", font=("Arial", 14, "bold"), text_color=("#d35400", "#f1c40f"))
        self.lbl_nav_status.pack(side="right", padx=15, pady=10)
        self.btn_prev = ctk.CTkButton(toolbar, text="السابق <", width=60, command=self.go_to_prev)
        self.btn_prev.pack(side="right", padx=5, pady=10)
        self.btn_first = ctk.CTkButton(toolbar, text="الأول |<", width=60, command=self.go_to_first)
        self.btn_first.pack(side="right", padx=5, pady=10)

    def clear_content(self):
        for widget in self.content_frame.winfo_children(): widget.destroy()

    def refresh_invoices_list(self): self.all_invoices = get_all_purchase_invoices_headers()

    def prepare_new_invoice(self):
        self.view_mode = False
        self.edit_mode = False
        self.current_invoice_index = -1
        self.lbl_nav_status.configure(text="فاتورة جديدة")
        self.btn_edit.configure(state="disabled")
        self.btn_delete.configure(state="disabled")
        self.invoice_items = []
        self.grand_total = 0.0
        self.current_invoice_number = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.show_step_1_account_selection()

    def load_invoice_to_ui(self, index):
        if index < 0 or index >= len(self.all_invoices): return
        self.view_mode = True
        self.edit_mode = False
        self.current_invoice_index = index
        inv = self.all_invoices[index]
        self.lbl_nav_status.configure(text=f"فاتورة {index + 1} من {len(self.all_invoices)}")
        self.btn_edit.configure(state="normal")
        self.btn_delete.configure(state="normal")
        self.selected_account_name = inv['account_name']
        self.selected_account_id = inv['account_id']
        self.current_invoice_number = inv['invoice_number']
        self.grand_total = inv['total_amount']
        raw_items = get_purchase_invoice_items_by_id(inv['id'])
        self.invoice_items = [{'product_id': r['product_id'], 'name': r['name'], 'qty': r['qty'], 'cost': r['cost'], 'total': r['total']} for r in raw_items]
        self.show_step_2_invoice_details()
        self.entry_date.delete(0, 'end')
        self.entry_date.insert(0, inv['invoice_date'])
        self.entry_date.configure(state="disabled")
        self.payment_type.set(inv['payment_method'])
        self.payment_type.configure(state="disabled")
        for item in self.invoice_items:
            self.tree.insert("", "end", values=(item['name'], item['qty'], item['cost'], item['total']))

    def go_to_first(self):
        if self.all_invoices: self.load_invoice_to_ui(0)
    def go_to_last(self):
        if self.all_invoices: self.load_invoice_to_ui(len(self.all_invoices) - 1)
    def go_to_prev(self):
        if self.all_invoices and self.current_invoice_index > 0: self.load_invoice_to_ui(self.current_invoice_index - 1)
    def go_to_next(self):
        if self.all_invoices and self.current_invoice_index < len(self.all_invoices) - 1: self.load_invoice_to_ui(self.current_invoice_index + 1)

    def delete_invoice(self):
        if messagebox.askyesno("تأكيد", "هل أنت متأكد من حذف هذه الفاتورة؟"):
            inv_id = self.all_invoices[self.current_invoice_index]['id']
            success, msg = delete_purchase_transaction(inv_id)
            if success:
                self.refresh_invoices_list()
                self.prepare_new_invoice()
                self.refresh_balance_callback()

    def enable_edit_mode(self):
        self.edit_mode = True
        self.view_mode = False
        self.lbl_nav_status.configure(text="وضع التعديل ✏️")
        self.show_step_2_invoice_details()
        inv = self.all_invoices[self.current_invoice_index]
        self.entry_date.delete(0, 'end')
        self.entry_date.insert(0, inv['invoice_date'])
        self.payment_type.set(inv['payment_method'])
        for item in self.invoice_items:
            self.tree.insert("", "end", values=(item['name'], item['qty'], item['cost'], item['total']))

    def show_step_1_account_selection(self):
        self.clear_content()
        ctk.CTkLabel(self.content_frame, text="الخطوة 1: اختيار المورد / الحساب", font=("Arial", 24, "bold"), text_color=("#27ae60", "#2ecc71")).pack(pady=20)
        self.entry_search = ctk.CTkEntry(self.content_frame, placeholder_text="اكتب اسم الشخص للبحث...", width=400, font=("Arial", 16))
        self.entry_search.pack(pady=10)
        self.entry_search.bind("<KeyRelease>", self.on_account_search_type)
        self.results_frame = ctk.CTkScrollableFrame(self.content_frame, width=400, height=250, fg_color=("gray90", "#1e1e1e"))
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
                btn = ctk.CTkButton(self.results_frame, text=acc['full_name'], command=lambda id=acc['id'], name=acc['full_name']: self.select_account(id, name), fg_color=("#27ae60", "#1e8449"), text_color="white", hover_color=("#2ecc71", "#196f3d"))
                btn.pack(fill="x", pady=5, padx=5)
        else:
            if len(search_text) > 0: self.show_add_new_account_form(search_text)
            else: self.new_account_frame.pack_forget()

    def show_add_new_account_form(self, search_text):
        self.new_account_frame.pack(pady=10, fill="x", padx=200)
        for widget in self.new_account_frame.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.new_account_frame, text="⚠️ بطاقة حساب جديدة:", text_color=("#c0392b", "#e74c3c")).pack(pady=5)
        self.new_name = ctk.CTkEntry(self.new_account_frame, width=300)
        self.new_name.insert(0, search_text)
        self.new_name.pack(pady=5)
        self.new_phone = ctk.CTkEntry(self.new_account_frame, width=300, placeholder_text="رقم الهاتف")
        self.new_phone.pack(pady=5)
        self.new_address = ctk.CTkEntry(self.new_account_frame, width=300, placeholder_text="العنوان الكامل")
        self.new_address.pack(pady=5)
        ctk.CTkButton(self.new_account_frame, text="حفظ ومتابعة", fg_color=("#2980b9", "#3498db"), text_color="white", command=self.save_new_account).pack(pady=10)

    def save_new_account(self):
        success, acc_id = add_account(self.new_name.get(), self.new_phone.get(), self.new_address.get())
        if success: self.select_account(acc_id, self.new_name.get())

    def select_account(self, acc_id, acc_name):
        self.selected_account_id = acc_id
        self.selected_account_name = acc_name
        self.show_step_2_invoice_details()

    def show_step_2_invoice_details(self):
        self.clear_content()

        # --- الجزء 1: الفوتر السفلي (يحزم أولاً ليأخذ مكانه الثابت بالأسفل) ---
        footer_frame = ctk.CTkFrame(self.content_frame, fg_color=("gray85", "#1f1f1f"), height=80)
        footer_frame.pack(side="bottom", fill="x", pady=(5, 0))
        
        self.lbl_grand_total = ctk.CTkLabel(footer_frame, text=f"المجموع الكلي: {self.grand_total:,.0f} $", font=("Arial", 22, "bold"), text_color="#e74c3c")
        self.lbl_grand_total.pack(side="right", padx=30, pady=15)

        if not self.view_mode:
            btn_text = "💾 حفظ التعديلات" if self.edit_mode else "💾 حفظ الفاتورة والترحيل"
            btn_color = "#f39c12" if self.edit_mode else "#27ae60"
            hover_color = "#d68910" if self.edit_mode else "#1e8449"
            self.btn_save_invoice = ctk.CTkButton(footer_frame, text=btn_text, font=("Arial", 18, "bold"), height=50, fg_color=btn_color, hover_color=hover_color, text_color="white", command=self.save_full_invoice)
            self.btn_save_invoice.pack(side="left", padx=30, pady=10, fill="x", expand=True)

        # --- الجزء 2: الرأس (ثابت في الأعلى) ---
        header_frame = ctk.CTkFrame(self.content_frame, fg_color=("gray85", "#2b2b2b"))
        header_frame.pack(side="top", fill="x", pady=(0, 5))
        
        ctk.CTkLabel(header_frame, text=f"فاتورة شراء | المورد: {self.selected_account_name}", font=("Arial", 18, "bold"), text_color=("#27ae60", "#2ecc71")).pack(pady=5)
        
        info_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(info_frame, text="التاريخ والوقت:").grid(row=0, column=3, padx=10)
        self.entry_date = ctk.CTkEntry(info_frame, width=150)
        self.entry_date.insert(0, datetime.now().strftime('%Y-%m-%d %H:%M'))
        self.entry_date.grid(row=0, column=2, padx=10)
        ctk.CTkLabel(info_frame, text="رقم الفاتورة:").grid(row=0, column=1, padx=10)
        ctk.CTkEntry(info_frame, textvariable=ctk.StringVar(value=self.current_invoice_number), state="disabled", width=150).grid(row=0, column=0, padx=10)
        ctk.CTkLabel(info_frame, text="نوع الدفع:").grid(row=1, column=3, padx=10, pady=5)
        self.payment_type = ctk.CTkComboBox(info_frame, values=["آجل (على الحساب)", "نقد (الصندوق)"])
        self.payment_type.grid(row=1, column=2, padx=10, pady=5)

        # --- الجزء 3: منطقة البحث عن المواد (ثابتة تحت الرأس) ---
        if not self.view_mode:
            search_area = ctk.CTkFrame(self.content_frame, fg_color="transparent")
            search_area.pack(side="top", fill="x", pady=5)
            
            search_row = ctk.CTkFrame(search_area, fg_color="transparent")
            search_row.pack(fill="x")
            ctk.CTkLabel(search_row, text="🔍 البحث عن المادة:", font=("Arial", 14, "bold")).pack(side="right", padx=10)
            self.entry_item_search = ctk.CTkEntry(search_row, width=350, placeholder_text="اكتب اسم المادة...")
            self.entry_item_search.pack(side="right")
            self.entry_item_search.bind("<KeyRelease>", self.on_item_search_type)

            self.dynamic_item_frame = ctk.CTkFrame(search_area, fg_color="transparent")
            self.dynamic_item_frame.pack(fill="x", pady=5)
            self.load_products_list("")

        # --- الجزء 4: الجدول الرئيسي (يأخذ كل المساحة المتبقية بالنص) ---
        self.table_container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.table_container.pack(side="top", fill="both", expand=True, pady=5)
        
        self.setup_invoice_table()

        # زر حذف المادة
        if not self.view_mode:
            self.btn_remove_item = ctk.CTkButton(self.table_container, text="🗑️ حذف المادة المحددة", width=150, fg_color="#c0392b", hover_color="#922b21", text_color="white", command=self.remove_selected_item)
            self.btn_remove_item.pack(side="bottom", pady=5, anchor="e")

    def setup_invoice_table(self):
        columns = ("name", "qty", "cost", "total")
        self.tree = ttk.Treeview(self.table_container, columns=columns, show="headings")
        self.tree.heading("name", text="اسم المادة")
        self.tree.heading("qty", text="العدد")
        self.tree.heading("cost", text="سعر المفرد")
        self.tree.heading("total", text="القيمة الإجمالية")
        self.tree.column("name", width=300, anchor="e")
        self.tree.column("qty", width=100, anchor="center")
        self.tree.column("cost", width=100, anchor="center")
        self.tree.column("total", width=100, anchor="center")
        
        # إضافة Scrollbar للجدول حتى لا يتمدد ويخفي الفوتر
        scrollbar = ttk.Scrollbar(self.table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def on_item_search_type(self, event): self.load_products_list(self.entry_item_search.get())

    def load_products_list(self, search_text):
        for widget in self.dynamic_item_frame.winfo_children(): widget.destroy()
        results = search_products(search_text)
        if results:
            tree_frame = ctk.CTkFrame(self.dynamic_item_frame, fg_color="transparent", height=120) # ارتفاع ثابت لنتائج البحث
            tree_frame.pack(fill="x", padx=5, pady=5)
            tree_frame.pack_propagate(False)
            
            columns = ("category", "price", "stock", "name")
            search_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
            search_tree.heading("category", text="الصنف")
            search_tree.heading("price", text="سعر الشراء")
            search_tree.heading("stock", text="العدد")
            search_tree.heading("name", text="اسم المادة")
            search_tree.column("category", width=80, anchor="center")
            search_tree.column("price", width=80, anchor="center")
            search_tree.column("stock", width=60, anchor="center")
            search_tree.column("name", width=250, anchor="e")
            
            s_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=search_tree.yview)
            search_tree.configure(yscrollcommand=s_scrollbar.set)
            
            search_tree.pack(side="left", fill="both", expand=True)
            s_scrollbar.pack(side="right", fill="y")

            for p in results: search_tree.insert("", "end", values=(p['category'], f"{p['cost_price']} $", p['stock'], p['name']), tags=(str(p['id']),))

            def on_select(event):
                selected = search_tree.selection()
                if selected:
                    prod_id = int(search_tree.item(selected[0], "tags")[0])
                    prod = next((p for p in results if p['id'] == prod_id), None)
                    if prod: self.show_add_to_cart_form(prod)
            search_tree.bind("<ButtonRelease-1>", on_select)
        else:
            if len(search_text) > 0: self.show_new_product_card(search_text)

    def show_new_product_card(self, search_text):
        card_inner = ctk.CTkFrame(self.dynamic_item_frame, fg_color="transparent")
        card_inner.pack(pady=5)
        ctk.CTkLabel(card_inner, text="⚠️ مادة جديدة:", text_color="#f39c12").grid(row=0, column=3, padx=5)
        self.new_p_name = ctk.CTkEntry(card_inner, width=150); self.new_p_name.insert(0, search_text); self.new_p_name.grid(row=0, column=2, padx=5)
        self.new_p_cat = ctk.CTkComboBox(card_inner, values=["هاتف", "اكسسوار", "أخرى"], width=100); self.new_p_cat.grid(row=0, column=1, padx=5)
        self.new_p_sell = ctk.CTkEntry(card_inner, width=100, placeholder_text="سعر المبيع"); self.new_p_sell.grid(row=0, column=0, padx=5)
        ctk.CTkButton(self.dynamic_item_frame, text="حفظ البطاقة", command=self.save_new_product_card).pack(pady=5)

    def save_new_product_card(self):
        try:
            success, p_id = add_product(self.new_p_name.get(), self.new_p_cat.get(), None, 0, float(self.new_p_sell.get() or 0), 0)
            if success: self.show_add_to_cart_form({'id': p_id, 'name': self.new_p_name.get(), 'category': self.new_p_cat.get(), 'cost_price': 0, 'stock': 0})
        except: pass

    def show_add_to_cart_form(self, product):
        for widget in self.dynamic_item_frame.winfo_children(): widget.destroy()
        self.current_selected_product = product
        form = ctk.CTkFrame(self.dynamic_item_frame, fg_color=("#1f6aa5", "#243447"), corner_radius=8)
        form.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(form, text=f"المادة: {product['name']} | مخزن: {product['stock']}", text_color="white", font=("Arial", 14, "bold")).pack(side="right", padx=15)
        
        self.entry_qty = ctk.CTkEntry(form, width=70); self.entry_qty.insert(0, "1"); self.entry_qty.pack(side="left", padx=5, pady=5)
        ctk.CTkLabel(form, text="الكمية:", text_color="white").pack(side="left")
        
        self.entry_cost = ctk.CTkEntry(form, width=80); self.entry_cost.insert(0, str(product['cost_price'])); self.entry_cost.pack(side="left", padx=5, pady=5)
        ctk.CTkLabel(form, text="السعر:", text_color="white").pack(side="left")
        
        ctk.CTkButton(form, text="إضافة ✅", width=80, fg_color="#27ae60", command=self.add_item_to_table).pack(side="left", padx=15)

    def add_item_to_table(self):
        try:
            qty = int(self.entry_qty.get()); cost = float(self.entry_cost.get())
            if qty <= 0: return
            total = qty * cost
            item = {'product_id': self.current_selected_product['id'], 'name': self.current_selected_product['name'], 'qty': qty, 'cost': cost, 'total': total}
            self.invoice_items.append(item)
            self.tree.insert("", "end", values=(item['name'], item['qty'], item['cost'], item['total']))
            self.grand_total += total
            self.lbl_grand_total.configure(text=f"المجموع الكلي: {self.grand_total:,.0f} $")
            self.entry_item_search.delete(0, 'end'); self.load_products_list("")
        except: pass

    def remove_selected_item(self):
        selected = self.tree.selection()
        if not selected: return
        idx = self.tree.index(selected[0])
        self.grand_total -= self.invoice_items.pop(idx)['total']
        self.lbl_grand_total.configure(text=f"المجموع الكلي: {self.grand_total:,.0f} $")
        self.tree.delete(selected[0])

    def save_full_invoice(self):
        if not self.invoice_items: return
        if self.edit_mode:
            success, msg = update_purchase_transaction(self.all_invoices[self.current_invoice_index]['id'], self.entry_date.get(), self.payment_type.get(), self.grand_total, self.invoice_items)
        else:
            success, msg = save_purchase_transaction(self.current_invoice_number, self.selected_account_id, self.entry_date.get(), self.payment_type.get(), self.grand_total, self.invoice_items)
        if success:
            messagebox.showinfo("نجاح", "تم حفظ الفاتورة بنجاح!")
            self.refresh_invoices_list(); self.prepare_new_invoice(); self.refresh_balance_callback()