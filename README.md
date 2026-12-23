# Product Photo Cleaner

[Türkçe](README.tr.md)

A Python script that cleans up a folder of product photos. It removes the background, puts the product on white and makes the colors a bit stronger.

![A mug on a desk, before and after](docs/before-after.png)

(The sample is a drawing, not a customer photo.)

## Usage

You need Python 3.11 or newer.

```bash
git clone https://github.com/tayronuk/product-photo-cleaner.git
cd product-photo-cleaner
pip install -r requirements.txt
python clean_photos.py input output
```

`input` is the folder with your photos. The results go to `output` as JPEG files, and the originals are not changed. The first run downloads the background removal model, about 180 MB. After that it works offline.

## Options

| Option | What it does |
|---|---|
| `--background "#f5f5f5"` | Use another background color |
| `--no-retouch` | Only change the background, leave the colors alone |
| `--workers 4` | Process more photos at the same time (uses more memory) |
| `--model u2net` | Use another [rembg](https://github.com/danielgatis/rembg) model |

It reads jpg, png, webp, bmp and tiff. If a photo fails, the script skips it and lists it at the end.

Glass, thin chains and white products on a white table can lose some edges, so check the results.

If lines or patterns from the table stay in the picture, try `--model u2net`. It removes busy backgrounds more completely.

To run the tests: `pip install pytest`, then `pytest`.
