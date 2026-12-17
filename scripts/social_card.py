"""Build a count-specific 1200x630 PNG without adding dependencies to refresh.py.

The compressed RGB sheet contains the fixed typesetting followed by one row
of monospaced glyphs. Only rebuilding the sheet requires a browser.
"""
from pathlib import Path
from struct import pack
import zlib

WIDTH, HEIGHT = 1200, 630
ALPHABET = "0123456789 PLUGINS·CATEOR,"
CELL, ROW = 21, 52
SHEET = Path(__file__).with_name("social-card.rgb.z")


def chunk(kind, data):
    return pack(">I", len(data)) + kind + data + pack(">I", zlib.crc32(kind + data))


def write_card(directory, plugins, categories):
    label = f"{plugins:,} PLUGINS  ·  {categories} CATEGORIES"
    left = (WIDTH - len(label) * CELL) // 2
    if left < 90:
        raise ValueError("Sharing card exceeds safe margins")
    pixels = bytearray(zlib.decompress(SHEET.read_bytes()))
    stride = WIDTH * 3
    if len(pixels) != stride * (HEIGHT + ROW):
        raise ValueError("Invalid card sheet")
    for y in range(ROW):
        for x, char in enumerate(label):
            src = (HEIGHT + y) * stride + ALPHABET.index(char) * CELL * 3
            dst = (423 + y) * stride + (left + x * CELL) * 3
            pixels[dst:dst+CELL*3] = pixels[src:src+CELL*3]
    raw = b"".join(b"\0" + pixels[i:i+stride] for i in range(0, HEIGHT * stride, stride))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    name = f"social-v1-{plugins}-{categories}.png"
    for filename in (name, "og.png"):
        (Path(directory) / filename).write_bytes(png)
    return name
