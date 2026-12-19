# AERONEX
## Yapay Zekâ Destekli Proaktif Uçak Bakım ve Yedek Parça Lojistik Optimizasyon Sistemi
19 Aralık 2026 — yarışma raporu taslağı

### Amaç
Geçmiş arıza bildirimleri, tedarikçi katalogları ve gözlenen uçuş aralıklarını karar destek amacıyla ilişkilendirmek. Sistem teşhis, uçuşa elverişlilik onayı veya otomatik bakım emri vermez.

### Mimari
```mermaid
flowchart TD
 FAA[FAA SDR] --> R[AeroRepeat]
 R --> S[AeroStock]
 ICC[ICCJET katalog] --> S
 BTS[BTS uçuş kayıtları] --> T[AeroSlot]
 REG[FAA sicil adayları] --> T
 R --> G[Ortak araştırma değerlendirmesi]
 S --> G
 T --> G
 G --> V{Bağımsız teknik ve operasyonel kanıt}
 V -->|Eksik| B[Atama engellenir]
 V -->|Doğrulanmış| H[İnsan incelemesi ve hedef optimizasyon]
```
Son iki aşama hedef mimaridir; doğrulanmış operasyonel atama gösterilmemiştir.

### Yöntem
AeroRepeat: aynı uçak kimliği ve JASC grubunda, olay ve bildirim tarihleri daha erken olan 365 günlük geçmiş kayıtlar arasında TF-IDF kosinüs benzerliği. Eğitim kesiti 2024 öncesidir. MiniLM ve eşit ağırlıklı hibrit skor ayrı pilot araştırmada aynı TF-IDF seçilmiş çiftler üzerinde hesaplanmıştır.
AeroStock: geçmiş rapordaki parça ve bileşen kimlikleri ayrı değerlendirilir; geçersiz kimlikler filtrelenir. Katalog eşleşmesi, miktar/durum ön filtresi ve teknik uygunluk birbirinden ayrılır.
AeroSlot: BTS uçuş zamanları saat dilimi ve gece geçişi kontrolleriyle UTC'ye dönüştürülür; aynı uçak ve istasyondaki ardışık uçuşlardan gözlenen yerde kalış aralıkları hesaplanır.

### Bulgular ve veri sürümleri
- İrem'in QA raporunda kullanılan FAA sürümü: 253854 kayıt; 68972 benzer rapor çifti, temizleme sonrası 21226 parça aday satırı. En son entegrasyonun tam regresyonu bekleniyor.
- BTS Aralık 2025: 582304 ham uçuş kaydı, 556335 gözlenen yerde kalış aralığı; İrem'in bağımsız doğrulama raporunda aynı sonuç bildirilmiştir.
- Kayra'nın önceki aday sürümüyle yaptığı ICCJET doğrulaması: 35212 katalog satırı, 21416 aday satırı, 384 katalog eşleşmesi, 70 benzersiz parça kimliği, 256 miktar/durum ön filtresini geçen satır. Teknik uygunluk doğrulanmış satır yok. Güncel 21226 aday için sonuç bekleniyor.
- Ayrı MiniLM pilotu: 254089 kaynak kayıt, 1209 pilot kayıt, 395 çift. 0.70 ve üzeri skor sayıları TF-IDF 76, MiniLM 125, hibrit 91. Bunlar doğruluk ölçütü değildir. Ayrıntılar: docs/minilm_real_pilot_results.md; GitHub Actions run 50535492252.
- 2026 FAA dosyaları güncellenmektedir; farklı snapshot sonuçları birleştirilmemelidir.

### Araştırma kısıtları
Uzman etiketleri, doğrulanmış parça talebi, tarihsel stok mevcudiyeti, teknik uyumluluk, bakım görev süreleri, personel kapasitesi, gerçek transfer fiyatı ve teslimat kanıtı eksiktir. Katalog ilanı fiziksel stok veya sertifikalı parça anlamına gelmez. Yerde kalış süresi onaylı bakım penceresi değildir. Bildirim zamanı kamusal erişim zamanının vekilidir. MiniLM model revizyonu kaydedilememiştir; eşik ve hibrit ağırlıklar keşifseldir. Sentetik araştırma verisi kullanılmamıştır; test paketi politika uyumu son inceleme beklemektedir. Tasarruf, arıza tahmin doğruluğu veya operasyonel optimizasyon başarısı iddia edilmez.

### Katkı
Araştırma prototipi, ayrı veri kaynaklarını izlenebilir bir aday değerlendirme akışında bir araya getirir ve eksik kanıt halinde operasyonel öneriyi engeller. Literatürde ilk olma iddiası doğrulanmamıştır.

### Teslimat durumu
Taslak; PR #4 son regresyonu ve ekip onayı sonrasında güncellenecek. Merge veya deploy yapılmamıştır.
