# FPV Dron Uçuş Süresi ve T/W Analizi

Python script to estimate hover flight time, thrust-to-weight ratio (T/W), C-rate, and battery voltage sag for a 4-motor FPV drone using real motor bench test data.

`T-MOTOR VELOX V2207 V3 1950KV + T-MOTOR T5143S-3 (5.1x4.3x3)` test tezgâhı verilerini kullanarak 4 motorlu bir FPV dronun itki-ağırlık oranını (T/W), asılı kalma (hover) gaz yüzdesini, tahmini uçuş süresini ve pil voltaj düşüşünü (sag) hesaplayan yeniden üretilebilir Python aracı.

![Kalkış Ağırlığı vs. Tahmini Uçuş Süresi ve T/W Oranı](gorsel/tw_ve_ucus_suresi.png)
*6S 1300 mAh LiPo (%80 kullanılabilir kapasite) için 500–950 g kalkış ağırlığı taraması. %20 gaz sınırının (896.8 g) solundaki bölge tezgâh ölçümü içermediğinden ekstrapolasyon belirsizlik bandı olarak gösterilmiştir.*

## Problem

Belirli bir 4 motorlu FPV dron konfigürasyonunda kalkış ağırlığı (AUW) arttıkça:
- (a) Asılı kalma (hover) gaz yüzdesi ve maksimum `T/W` oranı nasıl değişir?
- (b) %80 kullanılabilir pil kapasitesi kuralı altında tahmini uçuş süresi, C-rate ve voltaj düşüşü ne olur?
- (c) İdeal momentum teorisinin alt sınır gücü, gerçek tezgâh ölçümünden ne kadar sapar?

## Kısa Sonuç (650 g Baz AUW, 6S 1300 mAh)

Baz kurulumda (`R_cell = 12 mΩ`, `I_aux = 0.35 A`, kullanılabilir kapasite `1.04 Ah`) maksimum toplam itki `6290.0 g` (`T/W = 9.68`), motor başına hover itkisi `162.50 g` ve tahmini hover gazı `%14.5` bulunur. Bu nokta en düşük tezgâh ölçümünün (`%20` gaz, toplam `896.8 g`) altında kaldığından sonuç iki yöntemli bir aralık olarak raporlanır:

| Yöntem | Toplam Akım (A) | Uçuş Süresi (dk) | C-Rate | Hover Sag (V) |
|---|---:|---:|---:|---:|
| Doğrusal ekstrapolasyon | 8.93 | 6.99 | 6.87 C | 0.64 |
| Momentum (`T^(3/2)`) | 7.65 | 8.15 | 5.89 C | 0.55 |

- **AUW aralığı (doğrusal taban):** `500 g` için `8.98 dk` (`T/W = 12.58`), `950 g` için `4.70 dk` (`T/W = 6.62`).
- **Verim gözlemi:** Ölçülen elektriksel güç, ideal momentum alt sınırının yaklaşık **2.7–3.6 katı** üzerindedir; toplam verim (`P_ideal / P_elec`) `%80` gazda **`%36.8`** ile tepe yapar.

![Ölçülen Güç vs. İdeal Momentum Teorisi](gorsel/teori_vs_datasheet.png)
*Tek motor için tezgâh ölçüm gücü ile ideal momentum alt sınırının ve toplam sistem veriminin karşılaştırması (23.4–24.0 V, statik hava).*

## Girdiler ve Varsayımlar

Tüm sabitler [`veri/config.json`](veri/config.json), tezgâh ölçüm noktaları ise [`veri/datasheet_raw.csv`](veri/datasheet_raw.csv) dosyasındadır.

| Büyüklük | Değer | Kaynak / Varsayım |
|---|---|---|
| Motor ve pervane | `V2207 V3 1950KV` + `T5143S-3` | T-Motor ürün özellikleri ve test raporu (`girdi`) |
| Motor sayısı / çap | `4` adet / `5.1 in` (`A = 0.01318 m²`) | Quad-X geometri (`girdi`) |
| Pil paketi | `6S 1300 mAh` (`V_nom = 22.2 V`) | `%80` kullanılabilir oran → `1.04 Ah` (`girdi`) |
| Hücre iç direnci | `12 mΩ` (`R_pack = 72 mΩ`) | Varsayım (sağlıklı / orta yıpranmış LiPo) |
| Yardımcı sistem akımı | `0.35 A` | Varsayım (FC + alıcı + temel VTX) |
| Hava yoğunluğu / `g` | `1.225 kg/m³` / `9.81 m/s²` | Standart deniz seviyesi atmosfer |

## Belgeler ve Sınırlamalar

- Adım adım fiziksel denklemler: [`turetme.md`](turetme.md)
- Detaylı tablolar, datasheet sağlaması ve güvenilirlik tablosu: [`sonuc.md`](sonuc.md)

**Temel sınırlar:** Hesaplar durgun havada sabit asılı kalma (hover) içindir; rüzgâr, ileri uçuş aerodinamik sürüklenmesi, agresif gaz/PID darbeleri ve sıcaklığa/doluluk oranına bağlı iç direnç değişimi modellenmemiştir. Tezgâh verisi `23.4–24.0 V` aralığında ölçülmüş olup `sınama` amacıyla bağımsız bir saha uçuş logu henüz eklenmemiştir.

*Bağımsız çalışmadır, hakem denetiminden geçmemiştir.*

## Klasör Yapısı

```text
fpv-flight-calc/
├── betik/
│   ├── model.py              # Fiziksel hesap ve interpolasyon/ekstrapolasyon modülü
│   ├── denetim.py            # Aritmetik sağlama ve sayısal özet raporu
│   └── grafik.py             # Matplotlib grafik üreticisi
├── veri/
│   ├── config.json           # Dron, pil ve ortam parametreleri
│   └── datasheet_raw.csv     # T-Motor tezgâh test verisi
├── turetme.md                # Matematiksel model ve türetme adımları
├── sonuc.md                  # Tüm sayısal sonuçlar ve sınırlar
├── requirements.txt
├── tw_ve_ucus_suresi.png
├── teori_vs_datasheet.png
├── LICENSE
└── README.md
```

## Çalıştırma

```bash
pip install -r requirements.txt
python betik/denetim.py
python betik/grafik.py
```

*(Not: `betik/grafik.py` çalıştırıldığında grafikleri yerel olarak `gorsel/` klasörüne yazar.)*

## Kaynaklar

- T-Motor, *VELOX V2207 V3 Specifications & Test Report* (`T-MOTOR T5143S-3`, `1950KV`).
https://www.t-hobby.com/products/tmotor-velox-v2207-v3-motor

## Not
Çalışmada Github sayfası ve doküman düzenlemesi için yapay zekadan destek alınmıştır

## Lisans

Bu depodaki kodlar [MIT](LICENSE) lisanslıdır. T-Motor teknik verilerinin hakları ilgili üreticiye aittir.

---

### English Summary

This repository provides a reproducible Python tool (`numpy`, `pandas`, `matplotlib`) to estimate hover throttle, maximum thrust-to-weight ratio (`T/W`), flight time under the 80% usable capacity rule, C-rate, and linear ohmic voltage sag for a 4-motor 5-inch 6S FPV drone (`T-MOTOR V2207 V3 1950KV` with `T5143S-3` propellers). For a `650 g` AUW baseline (`6S 1300 mAh`), max `T/W` is `9.68` and estimated hover time lies between `6.99 min` (linear extrapolation) and `8.15 min` (momentum power scaling) because the hover point (`162.5 g`/motor) falls below the lowest bench measurement (`20%` throttle, `224.2 g`/motor). Measured electrical power exceeds the ideal momentum lower bound by `2.7–3.6x`, peaking at `36.8%` total efficiency at `80%` throttle. Forward-flight drag, wind, aggressive maneuvers, thermal effects, and independent flight logs are outside the scope of this model.
