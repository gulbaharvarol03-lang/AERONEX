# AERONEX kullanım kılavuzu
Python 3.11 ortamında depo geliştirme dalını açın.
```sh
pip install -r requirements.txt
streamlit run app.py
```
## AeroRepeat
Ön işlenmiş FAA SDR CSV yükleyin. Benzerlik analizi geçmiş rapor adaylarını listeler. Skor arıza olasılığı değildir.
## AeroStock
FAA SDR CSV yükleyin. Parça ve bileşen bildirim sıklıkları ayrı gösterilir. Stok miktarı veya talep tahmini değildir.
## AeroSlot
BTS Aralık 2025 ZIP içindeki CSV dosyasını çıkarıp yükleyin. Depodaki airport_timezones.csv referansı kullanılır. Sonuçlar geçmiş yerde kalış aralıklarıdır, onaylı bakım penceresi değildir.
## Veri ve sınırlar
Kaynaklar için data/README.md ve docs/aeroslot_data.md. Ham dosyalar depoda bulunmaz. Doğrulanmış görev, stok, personel ve kapasite olmadan atama kapalıdır. Gerçek olmayan veri yüklemeyin. Arayüz veri kökenini otomatik doğrulamaz.
## Test
python -m pytest -q tests/test_aeroslot.py tests/test_optimization_gate.py tests/test_app.py
Arayüz açılış testi uçtan uca veri analizini doğrulamaz. Canlı dağıtım ve operasyonel doğrulama henüz tamamlanmamıştır.
