import polars as pl
import time
import sys

student_id = sys.argv[1] if len(sys.argv) > 1 else "M2026201200"

def run_polars():
    cust = pl.scan_ndjson(f"customers_{student_id}.jsonl")
    orders = pl.scan_csv(
        f"orders_{student_id}.csv",
        schema_overrides={"order_id": pl.Int64, "customer_id": pl.Int64},
        infer_schema_length=10000
    )

    city_expr = (
        pl.col("city").cast(pl.String).str.strip_chars().str.to_lowercase()
        .replace({
            "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
            "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"
        })
        .alias("city")
    )

    cust_clean = (
        cust.unique(subset=["customer_id"], keep="first", maintain_order=True)
        .with_columns(city_expr)
        .select(["customer_id", "city"])
    )

    order_clean = (
        orders.unique(maintain_order=True)
        .with_columns([
            pl.col("amount").cast(pl.Float64, strict=False).alias("amount_num"),
            pl.col("order_date").str.strptime(pl.Date, format="%d.%m.%Y", strict=False)
        ])
        .filter(
            pl.col("amount_num").is_not_null()
            & (pl.col("amount_num") >= 0)
            & (pl.col("order_date") <= pl.date(2026, 12, 31))
        )
        .drop("amount")
        .rename({"amount_num": "amount"})
    )

    joined = (
        order_clean.join(cust_clean, on="customer_id", how="inner", validate="m:1")
        .with_columns(pl.col("status").str.to_lowercase().str.strip_chars())
    )

    # Tapşırığın 4(a) hissəsi: yalnız completed sifarişlər, şəhər x ay gəliri.
    city_month_lazy = (
        joined.filter(pl.col("status") == "completed")
        .with_columns(pl.col("order_date").dt.strftime("%Y-%m").alias("month"))
        .group_by(["city", "month"])
        .agg(pl.col("amount").sum().alias("revenue"))
        .sort(["city", "month"])
    )
    return joined, city_month_lazy

if __name__ == "__main__":
    durations = []
    result = None
    plan = None
    for _ in range(3):
        start = time.perf_counter()
        joined_lf, city_month_lf = run_polars()
        result = city_month_lf.collect()
        durations.append(time.perf_counter() - start)
        plan = city_month_lf.explain(optimized=True)

    print("Polars 3 ölçmənin vaxtları:", durations)
    print("Orta vaxt:", sum(durations) / len(durations), "saniyə")
    print("Optimallaşdırılmış plan:\\n", plan)
    print("Şəhər x ay nəticəsi:\\n", result)
    result.write_csv("polars_city_month_revenue.csv")
