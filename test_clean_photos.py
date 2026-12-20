from pathlib import Path

from PIL import Image

import clean_photos as cp


def test_output_names_do_not_collide():
    names = cp.output_names([Path("a.png"), Path("a.jpg"), Path("b.webp")])
    assert list(names.values()) == ["a_png.jpg", "a_jpg.jpg", "b.jpg"]


def test_find_images_skips_other_files(tmp_path):
    for name in ("b.JPG", "a.png", "notes.txt"):
        (tmp_path / name).touch()
    assert [p.name for p in cp.find_images(tmp_path)] == ["a.png", "b.JPG"]


def test_process_rotates_and_keeps_background_exact(tmp_path, monkeypatch):
    # Fake model: the left half is background, the right half is the product
    def fake_remove(image):
        image.paste((0, 0, 0, 0), (0, 0, image.width // 2, image.height))
        return image

    monkeypatch.setattr(cp, "remove_background", fake_remove)
    exif = Image.Exif()
    exif[0x0112] = 6  # rotated 90 degrees
    Image.new("RGB", (40, 20), "red").save(tmp_path / "in.jpg", exif=exif)

    cp.process(tmp_path / "in.jpg", tmp_path / "out.jpg", "#f0f0f0", True)

    with Image.open(tmp_path / "out.jpg") as out:
        assert out.size == (20, 40)
        assert out.getpixel((2, 20)) == (240, 240, 240)
        assert out.getpixel((17, 20))[0] > 200
    assert not list(tmp_path.glob("*.tmp"))
