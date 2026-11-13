#!/usr/bin/env python
"""Create compact contact sheets for visual QA of the EM package."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\CodexWork\mic-re")
PNG_DIR = ROOT / "论文6-broker预测" / "EM投稿包" / "10_Internal" / "99_QA" / "png"
OUT_DIR = ROOT / "论文6-broker预测" / "EM投稿包" / "10_Internal" / "99_QA" / "contact_sheets"


def natural_page_key(path: Path) -> tuple[str, int]:
    stem, number = path.stem.rsplit("-", 1)
    return stem, int(number)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pages = sorted(PNG_DIR.glob("*.png"), key=natural_page_key)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 22)
    for offset in range(0, len(pages), 4):
        batch = pages[offset : offset + 4]
        images = [Image.open(path).convert("RGB") for path in batch]
        width = max(image.width for image in images)
        height = max(image.height for image in images)
        label_height = 42
        margin = 24
        canvas = Image.new(
            "RGB",
            (width * 2 + margin * 3, (height + label_height) * 2 + margin * 3),
            "#B8B8B8",
        )
        draw = ImageDraw.Draw(canvas)
        for i, (path, image) in enumerate(zip(batch, images)):
            row, col = divmod(i, 2)
            x = margin + col * (width + margin)
            y = margin + row * (height + label_height + margin)
            canvas.paste(image, (x, y + label_height))
            draw.rectangle((x, y, x + width, y + label_height - 1), fill="white")
            draw.text((x + 8, y + 8), path.stem, fill="black", font=font)
        output = OUT_DIR / f"EM_QA_{offset // 4 + 1:02d}.png"
        canvas.save(output)
        print(output)


if __name__ == "__main__":
    main()
