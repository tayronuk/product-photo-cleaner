"""Batch product photo cleaner: removes the background, puts the product on white, saves a JPEG."""

import argparse
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps
from tqdm import tqdm

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}
JPEG_QUALITY = 95

_session = None


def init_worker(model: str) -> None:
    """Load the rembg model once per process. The first run downloads it (about 180 MB)."""
    global _session
    from rembg import new_session

    _session = new_session(model)


def find_images(folder: Path) -> list[Path]:
    return sorted(
        (p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS),
        key=lambda p: p.name.lower(),
    )


def output_names(images: list[Path]) -> dict[Path, str]:
    """Every output is a .jpg. If a.png and a.jpg both exist, keep the old extension in the name."""
    stems = [p.stem.lower() for p in images]
    return {
        p: f"{p.stem}.jpg" if stems.count(p.stem.lower()) == 1 else f"{p.stem}_{p.suffix[1:].lower()}.jpg"
        for p in images
    }


def remove_background(image: Image.Image) -> Image.Image:
    from rembg import remove

    return remove(image, session=_session).convert("RGBA")


def place_on_background(cutout: Image.Image, color: str) -> Image.Image:
    canvas = Image.new("RGB", cutout.size, color)
    canvas.paste(cutout, mask=cutout.getchannel("A"))
    return canvas


def enhance(image: Image.Image) -> Image.Image:
    image = ImageEnhance.Brightness(image).enhance(1.05)
    image = ImageEnhance.Contrast(image).enhance(1.05)
    image = ImageEnhance.Color(image).enhance(1.1)
    return ImageEnhance.Sharpness(image).enhance(1.5)


def save_jpeg(image: Image.Image, path: Path) -> None:
    """Write to a temp file first so a crash never leaves a half-written JPEG."""
    temp = path.with_name(path.name + ".tmp")
    try:
        image.save(temp, format="JPEG", quality=JPEG_QUALITY, optimize=True, subsampling=0)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def process(source: Path, target: Path, color: str, retouch: bool) -> None:
    with Image.open(io.BytesIO(source.read_bytes())) as opened:
        # Phone photos store rotation in EXIF, which the output would lose
        image = ImageOps.exif_transpose(opened).convert("RGBA")
    if retouch:
        # Retouch before the cutout, so the background color stays exactly as asked
        alpha = image.getchannel("A")
        image = enhance(image.convert("RGB"))
        image.putalpha(alpha)
    save_jpeg(place_on_background(remove_background(image), color), target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="folder with the photos")
    parser.add_argument("output", type=Path, help="folder for the results")
    parser.add_argument("--background", default="white", help="color name or hex code (default: white)")
    parser.add_argument("--no-retouch", action="store_true", help="only change the background")
    parser.add_argument("--workers", type=int, default=2, help="parallel processes (default: 2)")
    parser.add_argument("--model", default="isnet-general-use", help="rembg model name")
    args = parser.parse_args()

    if not args.input.is_dir():
        parser.error(f"input folder not found: {args.input}")
    if args.output.resolve() == args.input.resolve():
        parser.error("output folder must be different, otherwise the originals are overwritten")
    if args.workers < 1:
        parser.error("--workers must be at least 1")
    try:
        Image.new("RGB", (1, 1), args.background)
    except ValueError:
        parser.error(f"unknown color: {args.background}")

    images = find_images(args.input)
    if not images:
        print(f"No images found in {args.input}")
        return 1
    args.output.mkdir(parents=True, exist_ok=True)

    failed = []
    with ProcessPoolExecutor(min(args.workers, len(images)), initializer=init_worker, initargs=(args.model,)) as pool:
        jobs = {
            pool.submit(process, source, args.output / name, args.background, not args.no_retouch): source
            for source, name in output_names(images).items()
        }
        for job in tqdm(as_completed(jobs), total=len(jobs), unit="photo"):
            if job.exception():
                failed.append((jobs[job].name, job.exception()))

    print(f"{len(images) - len(failed)}/{len(images)} photos saved to {args.output}")
    for name, error in sorted(failed, key=lambda f: f[0]):
        print(f"  failed: {name}: {error}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
