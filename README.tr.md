# LibreTNX

**LibreTNX**, **LibreOffice Writer** ve **LibreOffice Calc** için geliştirilmiş; **Tanex A6 / Cep (OFC serisi)** ve **Tanex A4 Lazer (TW serisi)** etiket kağıtlarında lazer yazıcı besleme toleransı kalibrasyonu, satır/sütun boşluk aralığı ayarı, küçük A6 kağıtlar için **A4 Taşıyıcı Modu**, tek tıkla sıralı etiket klonlama, harici bağımlılıksız vektör **SVG QR Kod / Barkod** üretimi ve Calc tablosundan toplu baskı sunan iki dilli (**Türkçe / İngilizce**) eklenti ve şablon paketidir.

> [English Documentation (README.md)](README.md)

---

## Öne Çıkan Özellikler

1. **5 Sekmeli Birleşik Kontrol Merkezi (`LibreTNX` Menü & İkonlu Araç Çubuğu)**
   * Hem **Writer** hem **Calc** içinde çalışır; üst çubuktaki **`EN / TR`** düğmesiyle anlık dil değişimi yapılabilir.

2. **Gelişmiş Margin, Tolerans & Satır/Sütun Aralığı Aracı (`2. Margin / Tolerans`)**
   * **Canlı Yön Okları (`▲ ▼ ◄ ►`):** `0.1 / 0.2 / 0.5 / 1.0 mm` adımlarla açık belgedeki etiketleri pencereyi kapatmadan kaydırır.
   * **Dış Kenar & Satır/Sütun Aralığı Ayarı:** Açık belgede `Sol Dış`, `Üst Dış`, `Sütun Arası (X)` ve `Satır Arası (Y)` boşluklarını canlı olarak düzenler (özellikle `OFC-116` gibi `3.1 mm` satır aralıklı cep kağıtlarında kümülatif kaymayı tamamen ortadan kaldırır).
   * **Güvenli İç Boşluk & Lazer Kenar Koruması (`>= 4.5 mm`):** Yazı, QR ve barkodları kesim çizgilerinden ve yazıcının basamadığı kenar bölgesinden içeride tutar.
   * **A4 Taşıyıcı Modu (`A4 Carrier — Üst Orta`):** Lazer yazıcı sürücüsü A6 (`105 × 148 mm`) kağıdı otomatik olarak yatay çeviriyor veya reddediyorsa, A6 etiket ızgarasını standart **A4 Dikey (`210 × 297 mm`)** sayfanın üst-ortasına yerleştirir; yazıcı sürücüsünü **A4 Dikey** bırakıp A6 kağıdı manuel besleme tepsisine ortalayarak sorunsuz çıktı alabilirsiniz.
   * **Kalibrasyon Test Sayfası:** Düz kağıda `+ #No +` ve `(X, Y)` koordinatları basarak ışığa tutup milimetrik kontrol yapmanızı sağlar.

3. **Tek Tıkla Klonlama & Seri Numaralandırma (`3. Klonla`)**
   * Biçimli metinleri ve içindeki QR/barkod SVG görsellerini tüm sayfaya, yarım kalmış bir sayfadaki başlangıç numarasına veya otomatik eklenen yeni sayfalara kopyalar.
   * `{NO}` veya `{NO:001}` yazarak her kopyada otomatik artan sıra numarası (`001, 002...`) üretebilirsiniz.

4. **Vektör SVG QR Kod & Barkod Üretici (`4. QR & Barkod`)**
   * **QR Kod** (UTF-8 Türkçe destekli, L/M/Q/H), **Code 128**, **EAN-13** (12 hanede 13. kontrol hanesini otomatik hesaplar) ve **Code 39** türlerini net vektör SVG olarak gömer.

5. **Calc Tablosundan Toplu Etiket Üretimi (`5. Calc Toplu`)**
   * `Başlık | Alt Bilgi | QR/Barkod | Kopya Adedi` sütunlarından her ürün için belirtilen adet kadar tekrarlayan çok sayfalı Writer etiket belgesi üretir.

---

## Kurulum

### Yöntem 1: Eklenti (`.oxt`) ile Kurulum *(Önerilen)*
1. LibreOffice Writer veya Calc'ı açın.
2. **Araçlar → Uzantı Yöneticisi** (`Ctrl+Alt+E`) → **Ekle...** yolunu izleyin.
3. `LibreTNX.oxt` dosyasını seçip onaylayın ve LibreOffice'i yeniden başlatın.

Terminal üzerinden:
```bash
unopkg add --force LibreTNX.oxt
```

### Yöntem 2: Tek Dosyalık Python Makrosu (`LibreTNX.py`)
`macros/python/LibreTNX.py` dosyasını `~/.config/libreoffice/4/user/Scripts/python/` (Windows: `%APPDATA%\LibreOffice\4\user\Scripts\python\`) klasörüne kopyalayıp **Araçlar → Makrolar → Makroyu Çalıştır** menüsünden çalıştırabilirsiniz.

---

## Lisans
[GNU General Public License v3.0](LICENSE)
