# DECISIONS.md — Təmizləmə qərarları

## 1. E-poçtu boş olan müştərilər
- **Qərar:** Boş e-poçtları silməmək.
- **Alternativ:** E-poçtu boş olan müştəriləri tamamilə silmək.
- **Səbəb:** E-poçt şəhər üzrə gəlir və sifarişlərin müştəri ilə əlaqələndirilməsi üçün tələb olunmur. Silinsə, etibarlı sifariş tarixçəsi də itə bilər.

## 2. Təkrar müştəri ID-ləri
- **Qərar:** `customer_id` üzrə ilk qeydi saxlamaq.
- **Alternativ:** Təkrarların hamısını saxlamaq və ya təsadüfi birini seçmək.
- **Səbəb:** `customer_id` müştərinin açarıdır; təkrarlar `many_to_one` birləşməni poza və gəliri şişirdə bilər. Generator təkrar eyni qeydi əlavə etdiyi üçün ilk qeyd kifayətdir.

## 3. N/A və mənfi məbləğlər
- **Qərar:** Məbləği çevrilməyən və mənfi olan sifarişləri çıxarmaq.
- **Alternativ:** N/A dəyərləri medianla doldurmaq, mənfi dəyərləri sıfıra çevirmək.
- **Səbəb:** Medianla doldurmaq real olmayan gəlir yarada bilər; mənfi məbləğin bu tapşırıqda qaytarma/refund olduğunu göstərən ayrıca məlumat yoxdur.

## 4. Müştərisi tapılmayan sifarişlər
- **Qərar:** `indicator=True` ilə tapıb analitik cədvəldən çıxarmaq.
- **Alternativ:** Sifarişi saxlamaq və şəhəri `Unknown` yazmaq.
- **Səbəb:** Tapşırığın şəhər × ay gəlir pivotu üçün şəhər lazımdır. Müştəri əlaqəsi olmayan sifarişləri konkret şəhərə aid etmək mümkün deyil.

## 5. Outlier məbləğlər
- **Qərar:** IQR həddini aşan məbləğləri silməmək, ayrıca sayını göstərmək.
- **Alternativ:** IQR həddindən yuxarı bütün məbləğləri silmək və ya həddə kəsmək.
- **Səbəb:** Yüksək məbləğ səhv olduğunu sübut etmir. Mənbədə sifarişin maksimum mümkün məbləği verilməyib; buna görə əsassız silmə real satışları itirə bilər.

## 6. 2027 tarixləri
- **Qərar:** 2027-ci ilə düşən sifarişləri çıxarmaq.
- **Alternativ:** Tarixləri 2026-cı ilə dəyişmək.
- **Səbəb:** Tarixi təxmin etməklə düzəltmək düzgün deyil. Tapşırığın generatorunda sifarişlər 2026-cı il üçün yaradılır, 2027 tarixləri uyğunsuzdur.
