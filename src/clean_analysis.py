import pandas as pd
import re
import sys

student_id = sys.argv[1] if len(sys.argv) > 1 else "M2026201200"
customers_file = f"customers_{student_id}.jsonl"
orders_file = f"orders_{student_id}.csv"

# 1. Faylların oxunması
customers = pd.read_json(customers_file, lines=True)
orders = pd.read_csv(orders_file, keep_default_na=False)

print("CUSTOMERS:", customers.shape)
print(customers.info())
print(customers.isna().sum())
print("Şəhərlər:\n", customers["city"].value_counts(dropna=False))
print("\nORDERS:", orders.shape)
print(orders.info())
print(orders.isna().sum())
print("Statuslar:\n", orders["status"].value_counts(dropna=False))
print("Nümunə:\n", orders.sample(15, random_state=1))

# 2. Müştəri cədvəlinin təmizlənməsi
customers_clean = customers.drop_duplicates(subset="customer_id", keep="first").copy()

city_map = {
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lə nkəran": "Lənkəran", "lənkəran": "Lənkəran", "lankaran": "Lənkəran"
}
customers_clean["city"] = (
    customers_clean["city"].astype("string").str.strip().str.casefold().map(city_map)
)

def normalize_phone(value):
    digits = re.sub(r"\D", "", str(value))
    if digits.startswith("994"):
        return "+" + digits
    if digits.startswith("0"):
        return "+994" + digits[1:]
    return "+994" + digits

customers_clean["phone"] = customers_clean["phone"].map(normalize_phone)

# 3. Sifarişlərin təmizlənməsi və addımların jurnalı
orders_clean = orders.copy()
orders_clean["amount"] = pd.to_numeric(orders_clean["amount"], errors="coerce")
orders_clean["order_date"] = pd.to_datetime(
    orders_clean["order_date"], format="%d.%m.%Y", errors="coerce"
)

log = []
def log_step(name, before, after, reason):
    log.append({
        "addim": name,
        "evvel_setir": before,
        "sonra_setir": after,
        "tesir_eden_setir": before - after,
        "sebeb": reason
    })

before = len(orders_clean)
orders_clean = orders_clean.drop_duplicates()
log_step("Tam dublikat sifarişlərin silinməsi", before, len(orders_clean),
         "Eyni sifarişin təkrar hesablanaraq gəliri şişirtməsinin qarşısı alındı.")

before = len(orders_clean)
orders_clean = orders_clean.dropna(subset=["amount"])
log_step("N/A məbləğli sifarişlərin silinməsi", before, len(orders_clean),
         "Məbləğ olmadan gəlir hesablamaq mümkün deyil.")

before = len(orders_clean)
orders_clean = orders_clean[orders_clean["amount"] >= 0]
log_step("Mənfi məbləğli sifarişlərin silinməsi", before, len(orders_clean),
         "Bu datasetdə mənfi sifariş məbləği etibarlı satış kimi qəbul edilmir.")

before = len(orders_clean)
orders_clean = orders_clean[orders_clean["order_date"] <= pd.Timestamp("2026-12-31")]
log_step("2027-ci ilə düşən tarixlərin silinməsi", before, len(orders_clean),
         "Tapşırığın dataset dövrü 2026-cı ildir.")

# 4. Birləşdirmə: many-to-one əlaqə və indicator
joined = orders_clean.merge(
    customers_clean[["customer_id", "city"]],
    on="customer_id",
    how="left",
    validate="many_to_one",
    indicator=True
)
unmatched = int((joined["_merge"] == "left_only").sum())
before = len(joined)
joined = joined[joined["_merge"] == "both"].drop(columns="_merge")
log_step("Müştərisi tapılmayan sifarişlərin silinməsi", before, len(joined),
         f"{unmatched} sifarişin customer_id-si müştəri cədvəlində tapılmadı; şəhər üzrə hesabat üçün çıxarıldı.")

# Status ardıcıllığının normallaşdırılması
joined["status"] = joined["status"].astype("string").str.strip().str.lower()

# Outlier-lər silinmir: ayrıca hesabatlanır, çünki yüksək məbləğ avtomatik səhv demək deyil.
q1 = joined["amount"].quantile(0.25)
q3 = joined["amount"].quantile(0.75)
upper_iqr = q3 + 1.5 * (q3 - q1)
outlier_count = int((joined["amount"] > upper_iqr).sum())

# 5. Analitik nəticələr
completed = joined[joined["status"] == "completed"].copy()
completed["month"] = completed["order_date"].dt.to_period("M").astype(str)

pivot = pd.pivot_table(
    completed, index="city", columns="month",
    values="amount", aggfunc="sum", fill_value=0
)
pivot.to_csv("city_month_revenue.csv", encoding="utf-8-sig")

sorted_orders = joined.sort_values(["customer_id", "order_date", "order_id"])
days_between = sorted_orders.groupby("customer_id")["order_date"].apply(
    lambda s: (s.iloc[1] - s.iloc[0]).days if len(s) >= 2 else pd.NA
).dropna()
median_days = float(days_between.median())

month_revenue = completed.groupby("month")["amount"].sum().sort_values(ascending=False)
city_revenue = completed.groupby("city")["amount"].sum().sort_values(ascending=False)
city_month = completed.groupby(["city", "month"])["amount"].sum().sort_values(ascending=False)

# 6. Faylların saxlanması
customers_clean.to_csv("customers_clean.csv", index=False, encoding="utf-8-sig")
joined.to_csv("orders_clean.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")

print("\\n--- YEKUN ---")
print("Müştərilər: xam", len(customers), "-> təmiz", len(customers_clean))
print("Sifarişlər: xam", len(orders), "-> təmiz", len(joined))
print("Tapılmayan müştəri sayı:", unmatched)
print("Tamamlanmış sifariş sayı:", len(completed))
print("İlk iki sifariş arasındakı median gün:", median_days)
print("Ən çox gəlir olan ay:", month_revenue.index[0], round(month_revenue.iloc[0], 2))
print("Ən çox gəlir olan şəhər:", city_revenue.index[0], round(city_revenue.iloc[0], 2))
print("Ən yüksək şəhər-ay:", city_month.index[0], round(city_month.iloc[0], 2))
print("IQR yuxarı həddi:", round(upper_iqr, 2), "| outlier sayı:", outlier_count)
print("\\nŞəhər x ay pivot cədvəli:\\n", pivot)
