# test_db.py
from database.models import init_db, add_product, get_all_products

# 1. إنشاء الجداول
init_db()

# 2. إضافة أجهزة وهمية للتجربة
print("\n--- جاري إضافة أجهزة للمخزن ---")
status, msg = add_product("iPhone 15 Pro Max", "هاتف", "354123456789012", 1000, 1200, 5)
print(msg)

status, msg = add_product("Samsung Galaxy S24 Ultra", "هاتف", "358765432109876", 950, 1100, 3)
print(msg)

status, msg = add_product("شاحن أبل أصلي 20W", "اكسسوار", "", 15, 25, 50)
print(msg)

# 3. عرض المخزن
print("\n--- جرد المخزن الحالي ---")
products = get_all_products()
for p in products:
    print(f"المنتج: {p['name']} | العدد: {p['stock']} | السعر: {p['selling_price']}$")