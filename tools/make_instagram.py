"""Make an Instagram post image (1080x1350, portrait 4:5) for each live song.

Look: "split" layout. The faded photo sits on top with a torn edge; below it are
the big rank number in the song's ink, the title, artist, home base and label,
and the pull quote.

Images are saved to static/instagram/<rank>.png, so after the next push they
are also on the site at  https://unchartedtracks.danielwipert.com/static/instagram/<rank>.png

How to run (after python build.py, which prepares the faded photos):
    python tools/make_instagram.py          # makes images for live songs that don't have one yet
    python tools/make_instagram.py 47       # (re)makes the image for No. 47
    python tools/make_instagram.py --all    # remakes every live song's image

Needs: pip install playwright && playwright install chromium
"""
import html
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402  (reuses the site's own data loading and photo treatment)

OUT_DIR = ROOT / "static" / "instagram"

INK_HEX = {
    "red": "#F46F52", "mustard": "#E8B53E", "teal": "#3FA39A", "pink": "#EE8BB0", "cobalt": "#5A7FD6",
    "olive": "#A3A84E", "tangerine": "#F3954A", "sky": "#6DB6DE", "violet": "#9C80D0", "mint": "#8FD1B0",
}

TEMPLATE = """<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Newsreader:ital,wght@1,500&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
:root{--paper:#F2EDE3;--ink:#161412;--spot:#F46F52;--song:__INK__}
*{box-sizing:border-box}
body{margin:0;width:1080px;height:1350px;overflow:hidden;background:var(--paper);color:var(--ink);font-family:'Space Mono',monospace;position:relative}
.mono{font-family:'Space Mono',monospace;font-weight:700;letter-spacing:.08em}
.photo{position:absolute;left:0;right:0;top:0;height:860px;background:#4A3622 url('__PHOTO__') center __PHOTO_Y__/cover;
 clip-path:polygon(0 0,100% 0,100% 94%,95% 98%,90% 95%,84% 99%,78% 95.5%,72% 98.5%,66% 95%,60% 99%,54% 96%,48% 98.5%,42% 95%,36% 99%,30% 96%,24% 98.5%,18% 95%,12% 98%,6% 95.5%,0 98.5%)}
.plate{position:absolute;left:50px;top:46px;background:var(--ink);color:var(--paper);font-family:Anton;font-size:38px;letter-spacing:.06em;padding:6px 16px 8px;transform:rotate(-2deg)}
.issue{position:absolute;right:46px;top:46px;background:var(--spot);border:3px solid var(--ink);font-size:22px;padding:8px 14px;transform:rotate(5deg)}
.rank{position:absolute;left:46px;top:790px;font-family:Anton;font-size:380px;line-height:.8;color:var(--song);-webkit-text-stroke:6px var(--ink);transform:rotate(-3deg)}
.info{position:absolute;left:410px;right:50px;top:895px}
.title{font-family:Anton;font-size:104px;line-height:.95;text-transform:uppercase;overflow-wrap:break-word}
.artist{font-size:30px;margin-top:14px;letter-spacing:.05em;text-transform:uppercase}
.meta{font-size:20px;margin-top:18px;color:#4A453F;font-weight:400}
.radar{display:inline-block;margin-top:16px;background:var(--paper);color:var(--spot);border:3px solid var(--ink);box-shadow:3px 3px 0 var(--ink);font-size:18px;padding:6px 12px;transform:rotate(-2deg)}
.quote{position:absolute;left:410px;right:50px;bottom:56px;font-family:Newsreader;font-style:italic;font-weight:500;font-size:32px;line-height:1.28;border-top:3px solid var(--ink);padding-top:16px}
</style></head><body>
<div class="photo"></div>
<div class="plate">UNCHARTED TRACKS</div>
<div class="issue mono">TOP 50 · __YEAR__</div>
<div class="rank">__RANK__</div>
<div class="info" id="info">
  <div class="title" id="title">__TITLE__</div>
  <div class="artist mono">__ARTIST__</div>
  <div class="meta mono">__META__</div>
  __RADAR__
</div>
<div class="quote" id="quote">__QUOTE__</div>
<script>
// Shrink long titles and quotes until everything fits without overlapping.
function fit(){
const t=document.getElementById('title'), q=document.getElementById('quote'), info=document.getElementById('info');
// Start the text column just right of the big rank number (wide numbers like 50 need more room).
const edge=Math.ceil(document.querySelector('.rank').getBoundingClientRect().right)+22;
info.style.left=edge+'px'; q.style.left=edge+'px';
let ts=104; while((t.scrollWidth>t.clientWidth+1 || t.offsetHeight>220) && ts>48){ts-=4;t.style.fontSize=ts+'px';}
const clash=()=>q.getBoundingClientRect().top < info.getBoundingClientRect().bottom+24;
let qs=32; while(clash() && qs>26){qs-=2;q.style.fontSize=qs+'px';}
// Still too tight (for example a two-line title plus the badge): shrink the title, then the quote a little more.
while(clash() && ts>64){ts-=4;t.style.fontSize=ts+'px';}
while(clash() && qs>20){qs-=2;q.style.fontSize=qs+'px';}
}
</script>
</body></html>"""


def ink_hex(song):
    m = re.search(r"--ink-([a-z]+)", song["ink"])
    return INK_HEX.get(m.group(1) if m else "red", "#F46F52")


def page_for(song, site):
    meta_bits = [song["home_sticker"]]
    if song.get("record_label"):
        meta_bits.append(song["record_label"].upper())
    photo = (build.OUTPUT / song["cover_img"]).as_uri() if song.get("cover_img") else ""
    radar = '<div class="radar mono">UNDER THE RADAR</div>' if song.get("under_radar") else ""
    quote = song.get("pull_quote") or ""
    swaps = {
        "__INK__": ink_hex(song),
        "__PHOTO__": photo,
        # Optional per-song nudge: ig_photo_y (0 = top of photo, 100 = bottom). Default 28.
        "__PHOTO_Y__": f"{song.get('ig_photo_y', 28)}%",
        "__YEAR__": str(site["year"]),
        "__RANK__": str(song["rank"]),
        "__TITLE__": html.escape(song["title"]),
        "__ARTIST__": html.escape(song["artist"]),
        "__META__": html.escape(" · ".join(meta_bits)),
        "__RADAR__": radar,
        "__QUOTE__": html.escape(f"“{quote}”") if quote else "",
    }
    page = TEMPLATE
    for key, value in swaps.items():
        page = page.replace(key, value)
    return page


def main():
    args = sys.argv[1:]
    site, all_songs = build.load_data()
    songs = build.live_songs(site, all_songs)
    build.add_extras(songs)
    build.make_photos(songs)  # uses the cache from the last build, so this is quick

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if "--all" in args:
        todo = songs
    elif args:
        wanted = {int(a) for a in args if a.isdigit()}
        todo = [s for s in songs if s["rank"] in wanted]
    else:
        todo = [s for s in songs if not (OUT_DIR / f"{s['rank']}.png").exists()]

    if not todo:
        print("Nothing to make: every live song already has an Instagram image.")
        return

    work = ROOT / ".cache" / "instagram"
    work.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        for song in todo:
            html_file = work / f"{song['rank']}.html"
            html_file.write_text(page_for(song, site), encoding="utf-8")
            page.goto(html_file.as_uri())
            page.wait_for_timeout(1200)
            page.evaluate("document.fonts.ready.then(() => fit())")
            page.wait_for_timeout(300)
            out = OUT_DIR / f"{song['rank']}.png"
            page.screenshot(path=str(out))
            print(f"Made {out.relative_to(ROOT)}  (No. {song['rank']}: {song['title']})")
        browser.close()


if __name__ == "__main__":
    main()
