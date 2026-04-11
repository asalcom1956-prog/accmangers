# database/models.py
from database.connection import get_connection
import datetime
import calendar

def init_db():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # --- جداول النظام ---
        cursor.execute('''CREATE TABLE IF NOT EXISTS company_funds (id INTEGER PRIMARY KEY AUTOINCREMENT, fund_name TEXT UNIQUE NOT NULL, balance REAL DEFAULT 0)''')
        cursor.execute("INSERT OR IGNORE INTO company_funds (id, fund_name, balance) VALUES (1, 'الصندوق الرئيسي', 0)")
        # ابحث عن هذا السطر وعدله بس
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,  -- التأكد من وجود UNIQUE هنا
                purchase_price REAL DEFAULT 0.0,
                sale_price REAL DEFAULT 0.0,
                quantity INTEGER DEFAULT 0
            )
        ''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, category TEXT NOT NULL, imei TEXT UNIQUE, cost_price REAL NOT NULL, selling_price REAL NOT NULL, stock INTEGER NOT NULL)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS accounts (id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT UNIQUE NOT NULL, phone TEXT, address TEXT, balance REAL DEFAULT 0)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS purchase_invoices (id INTEGER PRIMARY KEY AUTOINCREMENT, invoice_number TEXT UNIQUE NOT NULL, account_id INTEGER, invoice_date TEXT, payment_method TEXT, total_amount REAL, FOREIGN KEY(account_id) REFERENCES accounts(id))''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS purchase_invoice_items (id INTEGER PRIMARY KEY AUTOINCREMENT, invoice_id INTEGER, product_id INTEGER, quantity INTEGER, cost_price REAL, total_price REAL, FOREIGN KEY(invoice_id) REFERENCES purchase_invoices(id), FOREIGN KEY(product_id) REFERENCES products(id))''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS sales_invoices (id INTEGER PRIMARY KEY AUTOINCREMENT, invoice_number TEXT UNIQUE NOT NULL, account_id INTEGER, invoice_date TEXT, payment_method TEXT, total_amount REAL, FOREIGN KEY(account_id) REFERENCES accounts(id))''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS sales_invoice_items (id INTEGER PRIMARY KEY AUTOINCREMENT, invoice_id INTEGER, product_id INTEGER, quantity INTEGER, sell_price REAL, total_price REAL, FOREIGN KEY(invoice_id) REFERENCES sales_invoices(id), FOREIGN KEY(product_id) REFERENCES products(id))''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS financial_transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, trans_type TEXT NOT NULL, account_id INTEGER, amount REAL NOT NULL, trans_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP, notes TEXT, FOREIGN KEY(account_id) REFERENCES accounts(id))''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS installments (id INTEGER PRIMARY KEY AUTOINCREMENT, invoice_id INTEGER, account_id INTEGER, guarantor_name TEXT, next_due_date DATE, FOREIGN KEY(invoice_id) REFERENCES sales_invoices(id), FOREIGN KEY(account_id) REFERENCES accounts(id))''')

        # --- التحديث الجديد: جدول المستخدمين وصلاحيات الدخول ---
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'Admin'
            )
        ''')
        # إضافة مستخدم افتراضي إذا كان الجدول فارغاً
        cursor.execute("INSERT OR IGNORE INTO users (id, username, password, role) VALUES (1, 'admin', 'admin', 'Admin')")

        conn.commit()
        print("System: Database tables initialized successfully.")
    except Exception as e:
        print(f"System Error (init_db): {e}")
    finally:
        if conn: conn.close()

# --- دالة التحقق من تسجيل الدخول ---
def verify_login(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    if user:
        return True, user
    return False, None

def add_one_month(sourcedate_str):
    try:
        sourcedate = datetime.datetime.strptime(sourcedate_str, '%Y-%m-%d').date()
        month = sourcedate.month - 1 + 1
        year = sourcedate.year + month // 12
        month = month % 12 + 1
        day = min(sourcedate.day, calendar.monthrange(year, month)[1])
        return datetime.date(year, month, day).strftime('%Y-%m-%d')
    except:
        return sourcedate_str

def get_cash_balance():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT balance FROM company_funds WHERE id = 1")
    result = cursor.fetchone()
    conn.close()
    return result['balance'] if result else 0.0

def search_products(search_text=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE name LIKE ? ORDER BY name ASC", ('%' + search_text + '%',))
    results = cursor.fetchall()
    conn.close()
    return results

def add_product(name, category, imei, cost_price, selling_price, stock):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        imei_value = None if imei == "" or imei is None else imei
        cursor.execute('''INSERT INTO products (name, category, imei, cost_price, selling_price, stock) VALUES (?, ?, ?, ?, ?, ?)''', (name, category, imei_value, cost_price, selling_price, stock))
        product_id = cursor.lastrowid
        conn.commit()
        return True, product_id
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def get_all_products():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products ORDER BY name ASC')
    products = cursor.fetchall()
    conn.close()
    return products

def search_accounts(search_text=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE full_name LIKE ? ORDER BY full_name ASC", ('%' + search_text + '%',))
    results = cursor.fetchall()
    conn.close()
    return results

def get_account_by_id(account_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE id = ?", (account_id,))
    result = cursor.fetchone()
    conn.close()
    return result

def add_account(full_name, phone, address):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO accounts (full_name, phone, address) VALUES (?, ?, ?)", (full_name, phone, address))
        account_id = cursor.lastrowid
        conn.commit()
        return True, account_id
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def save_purchase_transaction(invoice_number, account_id, invoice_date, payment_method, total_amount, items):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO purchase_invoices (invoice_number, account_id, invoice_date, payment_method, total_amount) VALUES (?, ?, ?, ?, ?)", (invoice_number, account_id, invoice_date, payment_method, total_amount))
        invoice_id = cursor.lastrowid
        for item in items:
            cursor.execute("SELECT stock, cost_price FROM products WHERE id = ?", (item['product_id'],))
            prod = cursor.fetchone()
            old_stock = prod['stock'] if prod['stock'] > 0 else 0
            old_cost = prod['cost_price']
            new_qty = item['qty']
            new_cost = item['cost']
            new_total_stock = old_stock + new_qty
            avg_cost = ((old_stock * old_cost) + (new_qty * new_cost)) / new_total_stock if new_total_stock > 0 else new_cost
            cursor.execute("INSERT INTO purchase_invoice_items (invoice_id, product_id, quantity, cost_price, total_price) VALUES (?, ?, ?, ?, ?)", (invoice_id, item['product_id'], new_qty, new_cost, item['total']))
            cursor.execute("UPDATE products SET stock = ?, cost_price = ? WHERE id = ?", (new_total_stock, avg_cost, item['product_id']))
        if "نقد" in payment_method: cursor.execute("UPDATE company_funds SET balance = balance - ? WHERE id = 1", (total_amount,))
        elif "آجل" in payment_method: cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (total_amount, account_id))
        conn.commit()
        return True, "تم الحفظ"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def get_all_purchase_invoices_headers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''SELECT p.id, p.invoice_number, p.invoice_date, p.payment_method, p.total_amount, p.account_id, a.full_name as account_name FROM purchase_invoices p JOIN accounts a ON p.account_id = a.id ORDER BY p.id ASC''')
    results = cursor.fetchall()
    conn.close()
    return results

def get_purchase_invoice_items_by_id(invoice_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''SELECT pi.product_id, pi.quantity as qty, pi.cost_price as cost, pi.total_price as total, pr.name as name FROM purchase_invoice_items pi JOIN products pr ON pi.product_id = pr.id WHERE pi.invoice_id = ?''', (invoice_id,))
    results = cursor.fetchall()
    conn.close()
    return results

def delete_purchase_transaction(invoice_id):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT account_id, payment_method, total_amount FROM purchase_invoices WHERE id = ?", (invoice_id,))
        header = cursor.fetchone()
        cursor.execute("SELECT product_id, quantity, cost_price FROM purchase_invoice_items WHERE invoice_id = ?", (invoice_id,))
        for item in cursor.fetchall():
            cursor.execute("SELECT stock, cost_price FROM products WHERE id = ?", (item['product_id'],))
            prod = cursor.fetchone()
            current_stock = prod['stock']
            current_cost = prod['cost_price']
            rev_qty = item['quantity']
            rev_cost = item['cost_price']
            new_stock = current_stock - rev_qty
            if new_stock > 0:
                avg_cost = ((current_stock * current_cost) - (rev_qty * rev_cost)) / new_stock
                if avg_cost < 0: avg_cost = 0
            else:
                avg_cost = current_cost
            cursor.execute("UPDATE products SET stock = ?, cost_price = ? WHERE id = ?", (new_stock, avg_cost, item['product_id']))
        if "نقد" in header['payment_method']: cursor.execute("UPDATE company_funds SET balance = balance + ? WHERE id = 1", (header['total_amount'],))
        elif "آجل" in header['payment_method']: cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (header['total_amount'], header['account_id']))
        cursor.execute("DELETE FROM purchase_invoice_items WHERE invoice_id = ?", (invoice_id,))
        cursor.execute("DELETE FROM purchase_invoices WHERE id = ?", (invoice_id,))
        conn.commit()
        return True, "تم الحذف"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def update_purchase_transaction(invoice_id, invoice_date, payment_method, total_amount, items):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT account_id, payment_method, total_amount FROM purchase_invoices WHERE id = ?", (invoice_id,))
        old_header = cursor.fetchone()
        account_id = old_header['account_id']
        cursor.execute("SELECT product_id, quantity, cost_price FROM purchase_invoice_items WHERE invoice_id = ?", (invoice_id,))
        for o_item in cursor.fetchall():
            cursor.execute("SELECT stock, cost_price FROM products WHERE id = ?", (o_item['product_id'],))
            prod = cursor.fetchone()
            current_stock = prod['stock']
            current_cost = prod['cost_price']
            rev_qty = o_item['quantity']
            rev_cost = o_item['cost_price']
            new_stock = current_stock - rev_qty
            if new_stock > 0:
                avg_cost = ((current_stock * current_cost) - (rev_qty * rev_cost)) / new_stock
                if avg_cost < 0: avg_cost = 0
            else:
                avg_cost = current_cost
            cursor.execute("UPDATE products SET stock = ?, cost_price = ? WHERE id = ?", (new_stock, avg_cost, o_item['product_id']))
        if "نقد" in old_header['payment_method']: cursor.execute("UPDATE company_funds SET balance = balance + ? WHERE id = 1", (old_header['total_amount'],))
        elif "آجل" in old_header['payment_method']: cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (old_header['total_amount'], account_id))
        cursor.execute("DELETE FROM purchase_invoice_items WHERE invoice_id = ?", (invoice_id,))
        cursor.execute("UPDATE purchase_invoices SET invoice_date = ?, payment_method = ?, total_amount = ? WHERE id = ?", (invoice_date, payment_method, total_amount, invoice_id))
        for item in items:
            cursor.execute("SELECT stock, cost_price FROM products WHERE id = ?", (item['product_id'],))
            prod = cursor.fetchone()
            old_stock = prod['stock'] if prod['stock'] > 0 else 0
            old_cost = prod['cost_price']
            new_qty = item['qty']
            new_cost = item['cost']
            new_total_stock = old_stock + new_qty
            if new_total_stock > 0: avg_cost = ((old_stock * old_cost) + (new_qty * new_cost)) / new_total_stock
            else: avg_cost = new_cost
            cursor.execute("INSERT INTO purchase_invoice_items (invoice_id, product_id, quantity, cost_price, total_price) VALUES (?, ?, ?, ?, ?)", (invoice_id, item['product_id'], new_qty, new_cost, item['total']))
            cursor.execute("UPDATE products SET stock = ?, cost_price = ? WHERE id = ?", (new_total_stock, avg_cost, item['product_id']))
        if "نقد" in payment_method: cursor.execute("UPDATE company_funds SET balance = balance - ? WHERE id = 1", (total_amount,))
        elif "آجل" in payment_method: cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (total_amount, account_id))
        conn.commit()
        return True, "تم التحديث"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def save_sales_transaction(invoice_number, account_id, invoice_date, payment_method, total_amount, items):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO sales_invoices (invoice_number, account_id, invoice_date, payment_method, total_amount) VALUES (?, ?, ?, ?, ?)", (invoice_number, account_id, invoice_date, payment_method, total_amount))
        invoice_id = cursor.lastrowid
        for item in items:
            cursor.execute("INSERT INTO sales_invoice_items (invoice_id, product_id, quantity, sell_price, total_price) VALUES (?, ?, ?, ?, ?)", (invoice_id, item['product_id'], item['qty'], item['price'], item['total']))
            cursor.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (item['qty'], item['product_id']))
        if "نقد" in payment_method: cursor.execute("UPDATE company_funds SET balance = balance + ? WHERE id = 1", (total_amount,))
        elif "آجل" in payment_method: cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (total_amount, account_id))
        conn.commit()
        return True, "تم الحفظ"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def save_installment_sales_transaction(invoice_number, account_id, invoice_date, total_amount, items, guarantor, due_date):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        payment_method = "آجل (أقساط)"
        cursor.execute("INSERT INTO sales_invoices (invoice_number, account_id, invoice_date, payment_method, total_amount) VALUES (?, ?, ?, ?, ?)", (invoice_number, account_id, invoice_date, payment_method, total_amount))
        invoice_id = cursor.lastrowid
        for item in items:
            cursor.execute("INSERT INTO sales_invoice_items (invoice_id, product_id, quantity, sell_price, total_price) VALUES (?, ?, ?, ?, ?)", (invoice_id, item['product_id'], item['qty'], item['price'], item['total']))
            cursor.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (item['qty'], item['product_id']))
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (total_amount, account_id))
        cursor.execute("INSERT INTO installments (invoice_id, account_id, guarantor_name, next_due_date) VALUES (?, ?, ?, ?)", (invoice_id, account_id, guarantor, due_date))
        conn.commit()
        return True, "تم حفظ فاتورة الأقساط بنجاح"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def get_all_sales_invoices_headers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''SELECT s.id, s.invoice_number, s.invoice_date, s.payment_method, s.total_amount, s.account_id, a.full_name as account_name FROM sales_invoices s JOIN accounts a ON s.account_id = a.id ORDER BY s.id ASC''')
    results = cursor.fetchall()
    conn.close()
    return results

def get_sales_invoice_items_by_id(invoice_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''SELECT si.product_id, si.quantity as qty, si.sell_price as price, si.total_price as total, pr.name as name FROM sales_invoice_items si JOIN products pr ON si.product_id = pr.id WHERE si.invoice_id = ?''', (invoice_id,))
    results = cursor.fetchall()
    conn.close()
    return results

def delete_sales_transaction(invoice_id):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM installments WHERE invoice_id = ?", (invoice_id,))
        cursor.execute("SELECT account_id, payment_method, total_amount FROM sales_invoices WHERE id = ?", (invoice_id,))
        header = cursor.fetchone()
        cursor.execute("SELECT product_id, quantity FROM sales_invoice_items WHERE invoice_id = ?", (invoice_id,))
        for item in cursor.fetchall(): cursor.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (item['quantity'], item['product_id']))
        if "نقد" in header['payment_method']: cursor.execute("UPDATE company_funds SET balance = balance - ? WHERE id = 1", (header['total_amount'],))
        else: cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (header['total_amount'], header['account_id']))
        cursor.execute("DELETE FROM sales_invoice_items WHERE invoice_id = ?", (invoice_id,))
        cursor.execute("DELETE FROM sales_invoices WHERE id = ?", (invoice_id,))
        conn.commit()
        return True, "تم الحذف بنجاح"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def update_sales_transaction(invoice_id, invoice_date, payment_method, total_amount, items):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT account_id, payment_method, total_amount FROM sales_invoices WHERE id = ?", (invoice_id,))
        old_header = cursor.fetchone()
        account_id = old_header['account_id']
        cursor.execute("SELECT product_id, quantity FROM sales_invoice_items WHERE invoice_id = ?", (invoice_id,))
        for o_item in cursor.fetchall():
            cursor.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (o_item['quantity'], o_item['product_id']))
        if "نقد" in old_header['payment_method']: cursor.execute("UPDATE company_funds SET balance = balance - ? WHERE id = 1", (old_header['total_amount'],))
        elif "آجل" in old_header['payment_method']: cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (old_header['total_amount'], account_id))
        cursor.execute("DELETE FROM sales_invoice_items WHERE invoice_id = ?", (invoice_id,))
        cursor.execute("UPDATE sales_invoices SET invoice_date = ?, payment_method = ?, total_amount = ? WHERE id = ?", (invoice_date, payment_method, total_amount, invoice_id))
        for item in items:
            cursor.execute("INSERT INTO sales_invoice_items (invoice_id, product_id, quantity, sell_price, total_price) VALUES (?, ?, ?, ?, ?)", (invoice_id, item['product_id'], item['qty'], item['price'], item['total']))
            cursor.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (item['qty'], item['product_id']))
        if "نقد" in payment_method: cursor.execute("UPDATE company_funds SET balance = balance + ? WHERE id = 1", (total_amount,))
        elif "آجل" in payment_method: cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (total_amount, account_id))
        conn.commit()
        return True, "تم التحديث بنجاح"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def add_financial_transaction(trans_type, account_id, amount, notes):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO financial_transactions (trans_type, account_id, amount, notes) VALUES (?, ?, ?, ?)''', (trans_type, account_id, amount, notes))
        if trans_type == 'قبض':
            cursor.execute("UPDATE company_funds SET balance = balance + ? WHERE id = 1", (amount,))
            cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, account_id))
            cursor.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,))
            acc_balance = cursor.fetchone()['balance']
            if acc_balance > 0:
                cursor.execute("SELECT id, next_due_date FROM installments WHERE account_id = ? ORDER BY next_due_date ASC LIMIT 1", (account_id,))
                nearest_inst = cursor.fetchone()
                if nearest_inst:
                    new_date = add_one_month(nearest_inst['next_due_date'])
                    cursor.execute("UPDATE installments SET next_due_date = ? WHERE id = ?", (new_date, nearest_inst['id']))
        elif trans_type == 'دفع':
            cursor.execute("UPDATE company_funds SET balance = balance - ? WHERE id = 1", (amount,))
            cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, account_id))
        conn.commit()
        return True, "تم حفظ السند"
    except Exception as e:
        if conn: conn.rollback()
        return False, str(e)
    finally:
        if conn: conn.close()

def get_recent_financial_transactions():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''SELECT f.id, f.trans_type, f.amount, f.trans_date, f.notes, a.full_name FROM financial_transactions f JOIN accounts a ON f.account_id = a.id ORDER BY f.id DESC LIMIT 50''')
    results = cursor.fetchall()
    conn.close()
    return results

def get_account_statement(account_id):
    conn = get_connection()
    cursor = conn.cursor()
    query = '''
        SELECT 'شراء' as invoice_type, pi.invoice_number, pi.invoice_date, pi.payment_method, pi.total_amount as invoice_total, pr.name as product_name, pii.quantity, pii.cost_price as price FROM purchase_invoices pi JOIN purchase_invoice_items pii ON pi.id = pii.invoice_id JOIN products pr ON pii.product_id = pr.id WHERE pi.account_id = ?
        UNION ALL
        SELECT 'مبيع' as invoice_type, si.invoice_number, si.invoice_date, si.payment_method, si.total_amount as invoice_total, pr.name as product_name, sii.quantity, sii.sell_price as price FROM sales_invoices si JOIN sales_invoice_items sii ON si.id = sii.invoice_id JOIN products pr ON sii.product_id = pr.id WHERE si.account_id = ?
        UNION ALL
        SELECT trans_type as invoice_type, 'TRX-' || id as invoice_number, trans_date as invoice_date, 'سند مالي' as payment_method, amount as invoice_total, notes as product_name, 1 as quantity, amount as price FROM financial_transactions WHERE account_id = ?
        ORDER BY invoice_date ASC, invoice_number ASC
    '''
    cursor.execute(query, (account_id, account_id, account_id))
    results = cursor.fetchall()
    conn.close()
    return results

def get_inventory_audit(search_text=""):
    conn = get_connection()
    cursor = conn.cursor()
    query = '''SELECT p.id, p.name, p.category, p.cost_price, p.stock, (SELECT IFNULL(SUM(quantity), 0) FROM purchase_invoice_items WHERE product_id = p.id) as total_bought, (SELECT IFNULL(SUM(quantity), 0) FROM sales_invoice_items WHERE product_id = p.id) as total_sold FROM products p WHERE p.name LIKE ? ORDER BY p.name ASC'''
    cursor.execute(query, ('%' + search_text + '%',))
    results = cursor.fetchall()
    conn.close()
    return results

def get_profits_report(search_text=""):
    conn = get_connection()
    cursor = conn.cursor()
    query = '''SELECT p.id, p.name, p.category, SUM(sii.quantity) as qty_sold, p.cost_price as avg_cost, SUM(sii.total_price) as total_revenue FROM sales_invoice_items sii JOIN products p ON sii.product_id = p.id WHERE p.name LIKE ? GROUP BY p.id ORDER BY total_revenue DESC'''
    cursor.execute(query, ('%' + search_text + '%',))
    results = cursor.fetchall()
    conn.close()
    return results

def get_due_installments():
    conn = get_connection()
    cursor = conn.cursor()
    query = '''SELECT a.full_name, i.guarantor_name, i.next_due_date FROM installments i JOIN accounts a ON i.account_id = a.id WHERE a.balance > 0'''
    cursor.execute(query)
    all_active = cursor.fetchall()
    conn.close()
    due_list = []
    today = datetime.date.today()
    for item in all_active:
        try:
            due_date = datetime.datetime.strptime(item['next_due_date'], '%Y-%m-%d').date()
            diff_days = (due_date - today).days
            if diff_days <= 3:
                item['days_left'] = diff_days
                due_list.append(item)
        except: pass
    return due_list