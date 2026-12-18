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

## Düzeltme dalı — 18 Aralık 2026
Önceki gece yarısı varsayımı artık kullanılmaz. CRS_DEP_TIME ve işaretli DEP_DELAY ile yerel kalkış tarihi yeniden kurulur; DEP_TIME ile karşılaştırılır. Havalimanı IANA saat dilimi ile UTC'ye dönüştürülür. ACTUAL_ELAPSED_TIME ile UTC varış hesaplanır ve DEST yerel ARR_TIME ile karşılaştırılır. Belirsiz DST saatleri, geçersiz HHMM, bilinmeyen saat dilimleri ve tutarsız kayıtlar kabul edilmez. Zamanı geçersiz bilinen uçakların tüm kayıtları ihtiyatlı biçimde dışlanır; çakışan uçuşlar da dışlanır. Bu seçim örneklem yanlılığı yaratabilir. 2400 gece yarısı olarak işlenir.

### Çalıştırma
`python -m modules.aeroslot data/raw/2025_12.csv --timezones data/raw/airport_timezones.csv --output data/processed/aeroslot.csv`

Saat dilimi dosyası airport,timezone sütunlarına sahip, kaynağı belgelenmiş IANA eşlemesi olmalıdır. Kaynak BTS: https://www.transtats.bts.gov/ . Kaggle aynasının tam URL'si ve ham dosya henüz bağımsız doğrulanmamıştır. DEP_DELAY ve ACTUAL_ELAPSED_TIME alanları da gereklidir; eksikse program durur. Ham dosya, eşleme kaynağı, SHA256, kayıt sayıları ve gerçek analiz çıktıları doğrulama öncesi kaydedilmelidir.

Çıktı CSV ve JSON denetim özeti üretir. Eksik uçuşlar, veri kapsamı dışında kalan uçuşlar ve filtrelenen kayıtlar nedeniyle gözlenen ardışıklık gerçek kesintisiz yerde kalışı garanti etmez. Yerde kalış onaylı bakım penceresi değildir. Bakım personeli, kapasite, parça ve gelecekteki uçuş planı bulunmadığından optimizasyon tamamlanmamıştır.

Mevcut birim testi korunmuştur; yeni zaman dönüşümü testleri ve gerçek veri çalıştırması henüz doğrulanmamıştır. Bu dal taslak olarak tutulmalıdır.

## Yüklenen Aralık 2025 dosyasının ölçülen denetimi
Kullanıcı tarafından yüklenen BTS isimli ZIP, 30.334.743 bayt sıkıştırılmış CSV üyesi ve 264.519.889 bayt açılmış CSV içerir. ZIP SHA256: a2af96d186bc9997fef47382b8589198281c9a722286d88f30032af8ee7dcd0f. Kaynak sunucuyla hash karşılaştırması yapılmamıştır. Tarihler 2025-12-01–2025-12-31. Toplam 582304 kayıt, 9001 iptal, 1379 yönlendirme, 571924 normal tamamlanan kayıt. Ham kapsamda 5729 benzersiz tescil ve 343 havalimanı. Seçilen 11 sütunda tamamlanan kayıtlarda eksik değer yok. Resmi CSV CamelCase sütunları için alias desteği eklendi. Bu sayılar UTC dönüşümü öncesi denetimdir; yerde kalış sonuçları değildir. Saat dilimi eşlemesi ve testler beklenmektedir.

## Aralık 2025 saat farkı tutarlılık denetimi
Yüklenen ZIP doğrudan pandas ile okunmuştur: 582304 toplam, 571924 normal tamamlanan uçuş, 343 havalimanı. 343 kodun referans UTC farkları Aralık için karşılaştırılmıştır. Yerel ARR_TIME - DEP_TIME - ACTUAL_ELAPSED_TIME, 1440 dakika modunda [-720,720) aralığına getirilerek hedef ve kaynak UTC farklarının farkıyla karşılaştırılmıştır. 571922 tam eşleşme (%99.9996503), 2 tutarsız kayıt: MCO-DTW -10 dk (beklenen 0), RDU-MSP -61 dk (beklenen -60). 5828 güzergah/fark kombinasyonu incelenmiştir. Bu iç tutarlılık denetimi bağımsız uçuş süresi ölçümü veya model doğruluğu değildir; mutlak saat dilimi ve tarih doğrulaması, DST ve uçuş sıralaması testleri ayrıca gereklidir. Kaynak: https://www.bts.gov/sites/bts.dot.gov/files/2024-12/Technical%20Directive%20No%20%2039%20On-Time%202025.pdf . Sentetik araştırma verisi kullanılmadı. Tam modül çalıştırması henüz yapılmadı.

## Yerde kalış çıktı denetimi
18 Aralık 2026: mevcut ground_intervals.csv dosyasının 556335 satırı pandas ile yeniden okunmuştur. dep_dt - prev_arr_dt dakika farkı ile ground_time_min karşılaştırılmıştır: 0 uyuşmazlık, 0 tam yinelenen çıktı satırı, minimum 9, maksimum 42798, ortalama 234.138943, medyan 73 dakika. 5680 tescil, 343 Origin kodu; (120,480] dakika aralığında 80017 gözlem. Çıktı zaman damgaları timezone-naive olduğundan UTC niteliği yalnızca bu dosyadan doğrulanamaz. Bu denetim ham uçuş eşleştirmesinin bağımsız yeniden üretimi veya birim testi değildir. Uzun aralıklar kesintisiz yerde kalış veya bakım uygunluğu olarak yorumlanmamalıdır. PR taslak kalmalıdır.

## Yeniden üretilebilirlik kontrolü
18 Aralık 2026: GitHub modülünün algoritması yerel ortamda yeniden yazılarak pandas 2.2.3 ile ham ZIP CSV üyesi üzerinde çalıştırıldı. 582304 ham, 571924 tamamlanan, 2 geçersiz zaman kaydı, 571728 zaman filtresi sonrası uçuş; 556335 aralık. Önceki UTC çıktısıyla tescil, kaynak ve hedef havalimanı, önceki varış, sonraki kalkış ve süre alanlarının sıralanmış satırları tamamen eşleşti. HHMM sınır değerleri ve New York 2025 DST belirsiz/geçersiz saatleri için fonksiyon kontrolleri geçti. Bunlar yerel yeniden oluşturulan kodun kontrolleridir; birebir Git checkout ve CI testi değildir. DST sınırını aşan gecikme hesabı ayrıca incelenmelidir. Filtrelenen uçuşlar ve veri kapsamı dışında kalan uçuşlar nedeniyle aralıklar bakım uygunluğu değildir. PR taslak kalır.
