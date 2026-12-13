# de-w2-M2026201200
# Həftə 2 fərdi tapşırıq — M2026201200

## 1. Mühit
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install pandas polars
```

## 2. Fərdi datanı yarat
```bash
python gen_w2.py M2026201200
```
ID-dən rəqəm hissəsi seed kimi istifadə olunur: `2026201200`. Fayllar tam ID ilə adlandırılır.

## 3. Pandas təmizləmə və analiz
```bash
python clean_analysis.py M2026201200
```
Bu skript ilkin yoxlamaları çap edir və `customers_clean.csv`, `orders_clean.csv`, `cleaning_log.csv`, `city_month_revenue.csv` yaradır.

## 4. Polars Lazy API
```bash
python polars_solution.py M2026201200
```
Üç ölçmənin vaxtını və `explain(optimized=True)` planını çap edir.

## 5. Git proses sübutu
Ən azı 6 mənalı commit edin:
1. `Add ID-specific data generator`
2. `Add initial data profiling`
3. `Clean customer duplicates and normalize cities`
4. `Clean order duplicates and invalid amounts`
5. `Validate customer-order join and create cleaning log`
6. `Add city-month analytics and report`
7. `Add Polars lazy implementation`

Xam JSONL/CSV fayllarını GitHub-a yükləməyin. `.gitignore` faylında onları istisna edin.

## 6. Ekran görüntüləri
Hər screenshot-da terminalda `whoami`, `date` və `M2026201200` görünsün.

## 7. İcra müddətlərinin müqayisəsi
```bash
python benchmark.py M2026201200
```
Bu skript hər iki həlli 3 dəfə işə salır və orta vaxtı hesablayır. Polars skripti əlavə olaraq `explain(optimized=True)` planını göstərir. Faktiki vaxt kompüterdən asılıdır.
