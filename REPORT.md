# REPORT.md — Həftə 2: Çirkli datanın təmizlənməsi

**Tələbə ID:** M2026201200  
**Seed:** 2026201200 (ID-dəki `M` prefiksi çıxarılaraq rəqəm hissəsi istifadə olunub)

## 1. İlkin məlumatların tanınması

Generator nəticəsində:
- `customers_M2026201200.jsonl`: **2,222 sətir**, 4 sütun.
- `orders_M2026201200.csv`: **61,563 sətir**, 5 sütun.

İlkin yoxlamada:
- Müştəri cədvəlində `email` sütununda **77 boş dəyər** var.
- Müştəri cədvəlində **22 təkrar customer_id** mövcuddur.
- Şəhər adları 11 fərqli yazılışda gəlib, halbuki məntiqi olaraq 4 şəhərdir.
- Sifarişlərdə **363 tam təkrar sətir** var.
- Məbləğ sütununda **179 N/A** və təkrarları nəzərə almadan **286 mənfi məbləğ** müşahidə olunur.
- **134** sifariş tarixi 2027-ci ilə düşür; datasetin əsas dövrü 2026-cı ildir.
- Statuslar `completed` və `Completed` kimi fərqli registrdə yazılıb.

## 2. Təmizləmə nəticələri

### Müştərilər
Müştəri cədvəlində `customer_id` unikal açar kimi götürüldü. Təkrar ID-lərdən birinci qeyd saxlanıldı: **2,222 → 2,200**. Şəhər adları `strip`, `casefold` və uyğunlaşdırma lüğəti ilə vahid formaya salındı: 11 yazılış → 4 standart şəhər. Telefon nömrələrinin formatı `+994` formasına normallaşdırıldı. E-poçtu boş olan **76 unikal müştəri** saxlanıldı, çünki e-poçt sifarişlərin şəhər üzrə analizi üçün məcburi sahə deyil.

### Sifarişlər

| Addım | Əvvəl | Sonra | Təsir edən |
|---|---:|---:|---:|
| İlkin sifarişlər | 61,563 | 61,563 | 0 |
| Tam dublikatların silinməsi | 61,563 | 61,200 | 363 |
| N/A məbləğlərin silinməsi | 61,200 | 61,021 | 179 |
| Mənfi məbləğlərin silinməsi | 61,021 | 60,739 | 282 |
| 2027-ci il tarixlərinin silinməsi | 60,739 | 60,607 | 132 |
| Müştərisi tapılmayan sifarişlərin silinməsi | 60,607 | **59,756** | 851 |

Beləliklə sifarişlər **61,563-dən 59,756-ya** endi. Müştərisi tapılmayan **851** sifariş `left` birləşməsində `indicator=True` ilə müəyyən edildi və analitik cədvəldə şəhəri məlum olmadığı üçün çıxarıldı. Birləşdirmə `validate="many_to_one"` ilə aparıldı.

## 3. Altı keyfiyyət ölçüsü

1. **Tamlıq:** `email` sahəsində 77 boş dəyər (təkrarlar çıxarıldıqdan sonra 76) tapıldı. E-poçt analitik hesablamada məcburi olmadığı üçün saxlanıldı; `amount`-ı N/A olan 179 sifariş çıxarıldı.
2. **Unikallıq:** 22 təkrar müştəri ID-si və 363 təkrar sifariş sətri tapıldı. Təkrarlar silindi.
3. **Düzgünlük:** 286 mənfi məbləğli ilkin sifariş qeydi tapıldı; dublikatlar çıxarılandan sonra 282 mənfi sifariş qaldı. Bunlar silindi.
4. **Ardıcıllıq:** Şəhər adlarının 11 variantı 4 standarta çevrildi; `Completed` və `completed` eyni formaya salındı.
5. **Vaxtında olma:** 134 ilkin sifariş tarixi 2027-ci ilə düşürdü; dublikatlar silindikdən sonra 132 belə sətir silindi.
6. **Dəqiqlik:** IQR qaydasına görə yuxarı hədd **113.955** oldu və təmizlənmiş sifarişlərdə 3,777 məbləğ bu həddi keçdi. Bunlar avtomatik silinmədi: böyük məbləğ mütləq səhv deyil. Orijinal məbləğlər saxlanıldı və outlier-lər hesabatda qeyd edildi.

## 4. Analitik nəticələr

Yalnız statusu normallaşdırıldıqdan sonra `completed` olan sifarişlər götürüldü:
- Tamamlanmış sifariş sayı: **29,939**.
- Müştərinin 1-ci və 2-ci sifarişi arasındakı gün fərqinin medianası: **9 gün**.
- Ən yüksək aylıq gəlir: **2026-08**, **378,573.23**.
- Ən yüksək ümumi şəhər gəliri: **Lənkəran**, **825,440.26**.
- Şəhər-ay kombinasiyasında ən yüksək gəlir: **Gəncə, 2026-11**, **221,417.22**.

Şəhər × ay pivot cədvəli `city_month_revenue.csv` faylına yazılır.

## 5. Pandas və Polars

Pandas həlli `clean_analysis.py`, Polars Lazy API həlli `polars_solution.py` faylındadır. Polars skripti `scan_ndjson`, `scan_csv`, lazy `filter`, `join`, `group_by` və `explain(optimized=True)` istifadə edir. Polars vaxtları və optimallaşdırılmış plan yerli kompüterdə skript işə salınarkən ölçülməlidir; bu hesabatda ölçülməmiş sürət rəqəmi uydurulmur. Üç ölçmənin orta vaxtını Polars skripti çap edir. Pandas üçün də eyni addımları 3 dəfə `time.perf_counter()` ilə ölçüb müqayisə etmək lazımdır.

## 6. Yekun

Müştəri cədvəli **2,222 → 2,200**, sifariş cədvəli **61,563 → 59,756** oldu. Dublikatlar, etibarsız məbləğlər, dövrə uyğun olmayan tarixlər və müştəri cədvəlində qarşılığı olmayan sifarişlər təmizləndi. Outlier məbləğlər sübut olmadan silinmədi.
