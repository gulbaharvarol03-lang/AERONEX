# AERONEX — Kullanım kılavuzu
Birleştirilmiş araştırma prototipi (9395a98) için kullanım kılavuzu.

## 1. Kurulum
Python 3.11 sanal ortamı oluşturun, requirements.txt bağımlılıklarını kurun ve python -m streamlit run app.py komutunu çalıştırın. Ayrıntılar ../README.md dosyasında.

## 2. FAA verisini hazırlama
Gerçek SDR dosyalarını data/raw altında yerel olarak saklayın. Kaynak tarihini ve SHA-256 değerini kaydedin.
```sh
python -m core.preprocess data/raw/SDR-2023.csv data/raw/SDR-2024.csv data/raw/SDR-2025.csv data/raw/SDR-2026.csv --output data/processed/processed_sdr.csv
```
Ön işleme audit JSON dosyasını saklayın. Ham dosyaları repoya göndermeyin.

## 3. AeroRepeat
Ön işlenmiş FAA SDR CSV alanına processed_sdr.csv yükleyin. Benzerlik analizi düğmesine basın. Sonuç CSV ve Geçmiş parça adayları CSV düğmeleriyle çıktıları indirin. Ekran ilk 1000 satırı gösterir; indirme tam sonucu içerir. Skor arıza olasılığı değildir. MiniLM ayrı araştırma testidir.

## 4. AeroStock
FAA SDR CSV alanına ham yıllık dosya yükleyin. Parça analizi düğmesine basın. Özet, parça ve bileşen gruplarını ayrı CSV olarak indirin. Geçersiz kimliklerin filtrelenme sayısını kontrol edin.
Tedarikçi envanteri eşleştirme bölümünde gerçek ICCJET CSV yükleyin (part_number, qty, condition zorunlu). AeroRepeat çıktısı oturumda mevcutsa otomatik kullanılabilir; aksi halde aday CSV yükleyin. Envanteri eşleştir düğmesine basın. Sonuçları indirin. catalog_matched yalnızca katalog eşleşmesidir; operational_stock_eligible yalnızca miktar/durum ön filtresidir; optimization_ready false kalır. Tekrarlı satırları fiziksel stok toplamı olarak yorumlamayın.

## 5. AeroSlot
BTS Aralık 2025 ZIP veya CSV yükleyin. ZIP tek CSV içermeli ve açılmış CSV en fazla 500 MB olmalıdır. Streamlit yükleme sınırı ayrıca geçerlidir; büyük ham CSV yerine ZIP tercih edin. Yerde kalış analizi düğmesine basın. Audit ve aralıklar CSV dosyasını inceleyin. Gözlenen aralıklar onaylı bakım penceresi değildir.

## 6. Genel değerlendirme
Oturumda hesaplanan dört metrik görüntülenir. Ortak araştırma CSV yükleyicisi dışarıda hesaplanan sonuçları gösterir, yeniden hesaplamaz veya doğrulamaz. Doğrulanmış ortak tarama dosyası yoksa bu bölümü boş bırakın. Operasyonel atama kapalıdır.

## 7. Sorun giderme
- Boş/eksik sütunlu girdi: doğru veri türünü ve başlıkları kontrol edin.
- Büyük dosya: ZIP veya gerçek kaynak kesiti kullanın; kesiti tam veri sonucu gibi sunmayın.
- Sayfa yenileme: oturum sonuçları kaybolabilir; önce CSV indirin.
- OR-Tools yükleme sorunu: Python 3.11 temiz ortamını kullanın.
- Veri bulunmadığı için atlanan testleri raporlayın; yapay kayıt üretmeyin.

## 8. Jüri demosu
Önceden doğrulanmış gerçek veri dosyalarıyla AeroRepeat → AeroStock → AeroSlot → Genel değerlendirme akışını gösterin. Sonuçları ve kanıt kapısını açıklayın. Canlı analiz başarısız olursa daha önce doğrulanmış çıktıyı tarih/sürüm bilgisiyle gösterin; bunu canlı hesaplama diye sunmayın.

Bu kılavuz kod incelemesine dayanır. En son birleşik commit üzerinde tam tarayıcı testi henüz doğrulanmamıştır.
