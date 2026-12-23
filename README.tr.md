# Ürün Fotoğrafı Temizleyici

[English](README.md)

Bir klasördeki ürün fotoğraflarını temizleyen Python betiği. Arka planı siler, ürünü beyaz zemine koyar ve renkleri biraz canlandırır.

![Masadaki bir kupa, öncesi ve sonrası](docs/before-after.png)

(Örnek bir çizimdir, müşteri fotoğrafı değildir.)

## Kullanım

Python 3.11 ya da üstü gerekir.

```bash
git clone https://github.com/tayronuk/product-photo-cleaner.git
cd product-photo-cleaner
pip install -r requirements.txt
python clean_photos.py input output
```

`input` fotoğrafların olduğu klasördür. Sonuçlar `output` klasörüne JPEG olarak yazılır, asıl dosyalar değişmez. İlk çalıştırmada yaklaşık 180 MB'lık arka plan silme modeli iner. Sonrasında internetsiz çalışır.

## Seçenekler

| Seçenek | Ne yapar |
|---|---|
| `--background "#f5f5f5"` | Başka bir arka plan rengi kullanır |
| `--no-retouch` | Yalnızca arka planı değiştirir, renklere dokunmaz |
| `--workers 4` | Aynı anda daha çok fotoğraf işler (daha çok bellek kullanır) |
| `--model u2net` | Başka bir [rembg](https://github.com/danielgatis/rembg) modeli kullanır |

jpg, png, webp, bmp ve tiff okur. Bir fotoğrafta hata olursa onu atlar ve sonda listeler.

Cam, ince zincir ve beyaz masadaki beyaz ürünlerde kenar kaybı olabilir, sonuçları kontrol et.

Masanın çizgileri ya da deseni fotoğrafta kalıyorsa `--model u2net` dene. Karışık arka planları daha iyi temizler.

Testler için: `pip install pytest`, sonra `pytest`.
