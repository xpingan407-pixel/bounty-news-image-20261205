#!/usr/bin/env python3
"""Create a deterministic, typography-only 1024px world-news poster."""
from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
PAPER = "#F7F4EE"
INK = "#15171C"
RED = "#C62828"
GREY = "#686A70"
RULE = "#D8D4CC"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TILES = [
    ("MARKETS", "Bitcoin below $50,000", "crypto slide deepens"),
    ("ECONOMY", "OECD lifts 2026 growth to 3.2%", "up from 2.9% forecast"),
    ("MIDDLE EAST", "US hits a 2nd Iranian mine drone", "Strait of Hormuz, CENTCOM"),
    ("EUROPE", "Lagarde to chair the WEF", "ECB chief starts in March"),
    ("UKRAINE", "German embassy damaged in Kyiv", "Berlin adds military aid"),
    ("ISRAEL", "Eisenkot rejects Netanyahu's unity offer", "pushes for a vote"),
]


def bbox_size(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def wrap_words(draw, text, font, max_width):
    lines, line = [], ""
    for word in text.split():
        candidate = word if not line else f"{line} {word}"
        if bbox_size(draw, candidate, font)[0] <= max_width:
            line = candidate
        else:
            if not line:
                raise ValueError(f"Word wider than tile: {word}")
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    if len(lines) > 3:
        raise ValueError(f"Headline exceeds three lines: {text}")
    return lines


def fit_line(draw, text, path, initial, minimum, width):
    for size in range(initial, minimum - 1, -1):
        font = ImageFont.truetype(path, size)
        if bbox_size(draw, text, font)[0] <= width:
            return font
    raise ValueError(f"Text cannot fit: {text}")


def letterspaced(draw, xy, text, font, fill, tracking=3):
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=font, fill=fill)
        x += draw.textlength(char, font=font) + tracking


def main():
    image = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(image)
    margin = 56
    content_right = SIZE - margin

    letterspaced(draw, (margin, 54), "WORLD NEWS", ImageFont.truetype(SANS_BOLD, 17), INK, 4)
    date = "5 DECEMBER 2026"
    date_font = fit_line(draw, date, SERIF_BOLD, 104, 30, content_right - margin)
    date_box = draw.textbbox((0, 0), date, font=date_font)
    date_y = 194 - date_box[3]
    if date_y < 80:
        raise ValueError("Date does not fit header")
    draw.text((margin, date_y - date_box[1]), date, font=date_font, fill=INK)
    draw.rectangle((margin, 222, content_right, 226), fill=RED)

    grid_top, grid_bottom = 260, 968
    col_gap, row_gap = 32, 0
    col_width = (content_right - margin - col_gap) // 2
    row_height = (grid_bottom - grid_top) // 3
    for row in (1, 2):
        y = grid_top + row * row_height
        draw.line((margin, y, content_right, y), fill=RULE, width=1)
    draw.line((margin + col_width + col_gap // 2, grid_top, margin + col_width + col_gap // 2, grid_bottom), fill=RULE, width=1)

    region_font = ImageFont.truetype(SANS_BOLD, 19)
    for idx, (region, headline, detail) in enumerate(TILES):
        row, col = divmod(idx, 2)
        x = margin + col * (col_width + col_gap)
        y = grid_top + row * row_height
        region_width = sum(draw.textlength(char, font=region_font) + 2 for char in region) - 2
        if region_width > col_width:
            raise ValueError(f"Region label exceeds tile: {region}")
        letterspaced(draw, (x, y + 24), region, region_font, RED, 2)

        selected = None
        for size in range(36, 23, -1):
            font = ImageFont.truetype(SANS_BOLD, size)
            lines = wrap_words(draw, headline, font, col_width)
            gap = 4
            if len(lines) <= 3 and len(lines) * (size + gap) - gap <= 116:
                selected = font, lines, gap
                break
        if selected is None:
            raise ValueError(f"Headline cannot fit tile: {headline}")
        font, lines, gap = selected
        headline_y = y + 60
        for n, line in enumerate(lines):
            draw.text((x, headline_y + n * (font.size + gap)), line, font=font, fill=INK)

        headline_bottom = headline_y + len(lines) * (font.size + gap) - gap
        detail_font = fit_line(draw, detail, SANS, 23, 12, col_width)
        detail_y = headline_bottom + 12
        detail_box = draw.textbbox((0, 0), detail, font=detail_font)
        draw.text((x, detail_y - detail_box[1]), detail, font=detail_font, fill=GREY)

    image.save("entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
