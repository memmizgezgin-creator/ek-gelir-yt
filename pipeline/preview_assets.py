"""Labeled contact sheet of downloaded images (assets/<id>) for a quick human check."""
import argparse
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

from common import ASSETS, OUT, load_json

TW, TH, COLS = 400, 260, 5


def film_sheets(vid: str, font, frames: int = 20) -> None:
    """Timestamped stills of every archive film, so the picture editor picks footage that fits the narration."""
    pages = OUT / vid / "assets"
    for old in pages.glob("films-*"):
        old.unlink()
    credits = {c["file"]: c["title"] for c in load_json(OUT / vid / "credits.json", [])}
    lines = []
    for n, film in enumerate(sorted(p for p in (ASSETS / vid / "films").glob("*") if p.is_file()), 1):
        try:
            length = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                    "-of", "csv=p=0", str(film)], text=True).strip())
        except (subprocess.CalledProcessError, ValueError):
            continue
        sheet = Image.new("RGB", (COLS * TW, (frames // COLS) * TH), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for i in range(frames):
            t = length * (i + 0.5) / frames
            still = pages / "films-tmp.jpg"
            still.unlink(missing_ok=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.1f}", "-i", str(film), "-frames:v", "1",
                            "-vf", f"scale={TW - 10}:-2", str(still)], check=False)
            if not still.exists():
                continue
            x, y = (i % COLS) * TW, (i // COLS) * TH
            sheet.paste(ImageOps.contain(Image.open(still).convert("L"), (TW - 10, TH - 40)).convert("RGB"), (x + 5, y + 5))
            d.text((x + 8, y + TH - 30), f"{int(t)} s", font=font, fill=(255, 210, 80))
        (pages / "films-tmp.jpg").unlink(missing_ok=True)
        sheet.save(pages / f"films-{n:02d}.jpg", quality=80)
        lines.append(f"films-{n:02d}.jpg\t{film.name}\t{int(length)} s\t{credits.get(film.name, '')}\n")
    if lines:
        (pages / "films.txt").write_text("".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    vid = ap.parse_args().vid
    files = []
    for p in sorted((ASSETS / vid).glob("*")):
        if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png"):
            try:
                Image.open(p).load()
                files.append(p)
            except Exception:
                print(f"[ek-gelir-yt] unreadable image removed: {p.name}")
                p.unlink()
    rows = (len(files) + COLS - 1) // COLS or 1
    sheet = Image.new("RGB", (COLS * TW, rows * TH), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    for i, p in enumerate(files):
        im = ImageOps.contain(Image.open(p).convert("RGB"), (TW - 10, TH - 40))
        x, y = (i % COLS) * TW, (i // COLS) * TH
        sheet.paste(im, (x + (TW - im.width) // 2, y + 5))
        d.text((x + 8, y + TH - 30), p.stem, font=f, fill=(255, 210, 80))
    out = OUT / vid / "assets-preview.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=80)
    # pages of 20 for the shot director (readable tiles) and a text list with Commons titles
    pages = OUT / vid / "assets"
    pages.mkdir(parents=True, exist_ok=True)
    for old in pages.glob("page-*.jpg"):
        old.unlink()
    per = 20
    for n in range(0, len(files), per):
        chunk = files[n:n + per]
        rows = (len(chunk) + COLS - 1) // COLS
        pg = Image.new("RGB", (COLS * TW, rows * TH), (20, 20, 20))
        dp = ImageDraw.Draw(pg)
        for i, p in enumerate(chunk):
            im = ImageOps.contain(Image.open(p).convert("RGB"), (TW - 10, TH - 40))
            x, y = (i % COLS) * TW, (i // COLS) * TH
            pg.paste(im, (x + (TW - im.width) // 2, y + 5))
            dp.text((x + 8, y + TH - 30), p.name, font=f, fill=(255, 210, 80))
        pg.save(pages / f"page-{n // per + 1:02d}.jpg", quality=82)
    credits = {c["file"]: c["title"] for c in load_json(OUT / vid / "credits.json", [])}
    (OUT / vid / "assets.txt").write_text("".join(f"{p.name}\t{credits.get(p.name, '')}\n" for p in files))
    film_sheets(vid, f)
    print(f"[ek-gelir-yt] {len(files)} images -> {out}, {pages}/page-*.jpg, assets.txt")


if __name__ == "__main__":
    main()
