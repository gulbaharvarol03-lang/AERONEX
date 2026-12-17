# AEROSLOT Veri Dokümantasyonu

- **Kaynak:** U.S. Bureau of Transportation Statistics (BTS) — Reporting Carrier On-Time Performance
- **Dönem:** Aralık 2025 (`data/raw/2025_12.csv`)
- **Erişim Notu:** Doğrudan `transtats.bts.gov` erişim sorunu nedeniyle aynı resmi BTS tablosunun Kaggle aynasından indirilmiştir. Ham CSV dosyası GitHub deposuna yüklenmez; yalnızca yerel analizde kullanılır.

## Kullanılan Sütunlar
- `FL_DATE`: Uçuş tarihi
- `TAIL_NUM`: Uçak kuyruk numarası (ardışık uçuş eşleştirmesi için anahtar alan)
- `ORIGIN` / `DEST`: Kalkış ve varış havalimanı kodları
- `CRS_DEP_TIME` / `DEP_TIME`: Planlanan ve gerçekleşen kalkış saatleri (HHMM)
- `CRS_ARR_TIME` / `ARR_TIME`: Planlanan ve gerçekleşen varış saatleri (HHMM)
- `CANCELLED` / `DIVERTED`: İptal ve yönlendirme bayrakları

## Veri Temizliği ve Varsayımlar
1. `CANCELLED == 0` ve `DIVERTED == 0` olan gerçekleşmiş uçuşlar filtrelenir.
2. `TAIL_NUM`, `DEP_TIME` veya `ARR_TIME` değeri eksik olan satırlar çıkarılır.
3. Varış saati kalkış saatinden küçük görünen gece yarısı geçişli uçuşlara `+1 gün` eklenir.
4. Ardışık uçuş çiftleri yalnızca aynı uçak (`TAIL_NUM`) için önceki varış havalimanı ile sonraki kalkış havalimanı eşleştiğinde (`prev_dest == ORIGIN`) ve yerde kalış süresi `>= 0` dakika olduğunda hesaba katılır.