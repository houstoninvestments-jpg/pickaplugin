"""Optional design-time rebuild. Install Playwright, Chromium, Pillow and Fraunces Bold."""
from io import BytesIO
from os import environ
import zlib
from PIL import Image
from playwright.sync_api import sync_playwright
from social_card import WIDTH, HEIGHT, ALPHABET, CELL, ROW, SHEET

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=environ.get('CHROMIUM'))
    page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT + ROW})
    page.set_content("""<meta charset=utf-8><style>
    body{margin:0;background:#f3efe6;color:#16130f;text-align:center}
    main{position:absolute;top:112px;left:110px;width:980px;height:391px;
    border-top:5px double;border-bottom:2px solid}
    header{font:24px DejaVu Sans Mono;letter-spacing:5px;margin:24px 0 20px;color:#675e52}
    h1{font:700 135px/1.1 Fraunces;letter-spacing:-6px;margin:0}
    span{color:#c8381e}
    p{font:39px Georgia,Liberation Serif;margin:10px 0}
    footer{position:absolute;display:flex;color:#ac321c;font:bold 29px DejaVu Sans Mono}
    b{display:block;white-space:pre}
    </style><main><header>THE INDEPENDENT CATALOG</header>
    <h1>Pick<span>A</span>Plugin</h1><p>Find plugins for ChatGPT and Codex</p></main>"""
    + f'<footer style="top:{HEIGHT}px;line-height:{ROW}px">'
    + ''.join(f'<b style="width:{CELL}px">{c}</b>' for c in ALPHABET) + '</footer>')
    assert page.locator("h1").evaluate("h=>h.offsetHeight<160")
    sheet = Image.open(BytesIO(page.screenshot())).convert('RGB')
    SHEET.write_bytes(zlib.compress(sheet.tobytes(), 9))
    browser.close()
