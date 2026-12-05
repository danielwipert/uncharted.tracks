"""Make the link-preview picture (static/img/share.png, 1200x630) that shows up
when someone shares the site on Facebook, iMessage, etc.

It renders a small HTML card in a headless browser and saves a screenshot.
Run once (or after changing the look):  python tools/make_share_card.py
Needs: pip install playwright && playwright install chromium
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "img" / "share.png"

HTML = """<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Space+Mono:wght@700&family=Permanent+Marker&display=swap" rel="stylesheet">
<style>
 body{margin:0;width:1200px;height:630px;background:#F2EDE3;font-family:'Space Mono',monospace;color:#161412;overflow:hidden;position:relative}
 .left{position:absolute;left:70px;top:62px}
 .plate{display:inline-block;background:#161412;color:#F2EDE3;font-family:Anton;font-size:52px;padding:4px 18px 6px;transform:rotate(-2deg)}
 .issue{margin-top:22px;font-size:20px;letter-spacing:.06em}
 .top{font-family:Anton;font-size:250px;line-height:.86;margin-top:10px}
 .year{display:inline-block;background:#F46F52;font-size:26px;padding:6px 14px;transform:rotate(-3deg);margin-top:4px}
 .wall{position:absolute;right:60px;top:70px;display:grid;grid-template-columns:repeat(2,190px);gap:26px}
 .pol{background:#F1E5C0;border:2px solid #161412;box-shadow:4px 4px 0 #161412;padding:9px 9px 34px;position:relative}
 .pol .ph{height:172px;background:#3A332C;display:flex;align-items:center;justify-content:center;font-family:'Permanent Marker';font-size:56px;color:#8F877A}
 .pol .n{position:absolute;right:-12px;bottom:18px;width:54px;height:54px;border-radius:50%;border:2px solid #161412;display:flex;align-items:center;justify-content:center;font-family:Anton;font-size:26px}
 .pol:nth-child(1){transform:rotate(-3deg)} .pol:nth-child(2){transform:rotate(2deg)} .pol:nth-child(3){transform:rotate(1.5deg)} .pol:nth-child(4){transform:rotate(-2deg)}
 .bar{position:absolute;left:0;right:0;bottom:0;height:16px;background:#F46F52}
</style></head><body>
 <div class="left">
  <div class="plate">UNCHARTED TRACKS</div>
  <div class="issue">THE 2026 ISSUE · DAN WIPERT</div>
  <div class="top">TOP 50</div>
  <div class="year">OF 2026 · COUNTING DOWN NOW</div>
 </div>
 <div class="wall">
  <div class="pol"><div class="ph">??</div><div class="n" style="background:#F46F52">50</div></div>
  <div class="pol"><div class="ph">??</div><div class="n" style="background:#E8B53E">49</div></div>
  <div class="pol"><div class="ph">??</div><div class="n" style="background:#3FA39A">48</div></div>
  <div class="pol"><div class="ph">??</div><div class="n" style="background:#EE8BB0">47</div></div>
 </div>
 <div class="bar"></div>
</body></html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    page.set_content(HTML)
    page.wait_for_timeout(1500)  # let the fonts load
    page.screenshot(path=str(OUT))
    browser.close()
print(f"Saved {OUT.relative_to(ROOT)}")
