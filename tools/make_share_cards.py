"""Make a link-preview card (1200x630) for each live song: what Slack, iMessage,
LinkedIn, Facebook and X show when someone shares a song's link.

Look: the faded photo on the left with a torn edge; on the right the Uncharted
Tracks plate, the big rank in the song's ink, the title, artist and home base.
Saved to static/share/<rank>.jpg and used by the song page's og:image tag.

How to run (after python build.py):
    python tools/make_share_cards.py        # makes cards for live songs that don't have one yet
    python tools/make_share_cards.py 33     # (re)makes No. 33's card
    python tools/make_share_cards.py --all  # remakes every live song's card
Needs: pip install playwright && playwright install chromium
"""
import html, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
from tools.make_instagram import ink_hex  # noqa: E402

OUT_DIR = ROOT / "static" / "share"

TEMPLATE = """<!doctype html><html><head>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
:root{--paper:#F2EDE3;--ink:#161412;--spot:#F46F52;--song:__INK__}
*{box-sizing:border-box}
body{margin:0;width:1200px;height:630px;overflow:hidden;background:var(--paper);color:var(--ink);font-family:'Space Mono',monospace;position:relative}
.mono{font-family:'Space Mono',monospace;font-weight:700;letter-spacing:.08em}
.photo{position:absolute;left:0;top:0;bottom:0;width:560px;background:#4A3622 url('__PHOTO__') __PHOTO_X__ __PHOTO_Y__/cover;
 clip-path:polygon(0 0,100% 0,96% 6%,99% 12%,95.5% 18%,98.5% 24%,95% 30%,99% 36%,96% 42%,98.5% 48%,95% 54%,99% 60%,96% 66%,98.5% 72%,95% 78%,99% 84%,95.5% 90%,98% 95%,96% 100%,0 100%)}
.plate{position:absolute;left:28px;top:28px;background:var(--ink);color:var(--paper);font-family:Anton;font-size:30px;letter-spacing:.06em;padding:4px 14px 6px;transform:rotate(-2deg)}
.right{position:absolute;left:610px;right:50px;top:46px;bottom:40px;display:flex;flex-direction:column}
.issue{align-self:flex-start;background:var(--spot);border:3px solid var(--ink);font-size:18px;padding:6px 12px;transform:rotate(-2deg)}
.rank{font-family:Anton;font-size:210px;line-height:.86;color:var(--song);-webkit-text-stroke:5px var(--ink);margin-top:18px}
.title{font-family:Anton;font-size:72px;line-height:.98;text-transform:uppercase;margin-top:14px;overflow-wrap:break-word}
.artist{font-size:24px;margin-top:12px;text-transform:uppercase}
.meta{font-size:16px;margin-top:10px;color:#4A453F;font-weight:400}
.bar{position:absolute;left:560px;right:0;bottom:0;height:14px;background:var(--song)}
</style></head><body>
<div class="photo"></div>
<div class="plate">UNCHARTED TRACKS</div>
<div class="right" id="right">
  <div class="issue mono">TOP 50 OF __YEAR__</div>
  <div class="rank">NO. __RANK__</div>
  <div class="title" id="title">__TITLE__</div>
  <div class="artist mono">__ARTIST__</div>
  <div class="meta mono">__META__</div>
</div>
<div class="bar"></div>
<script>
function fit(){
 const t=document.getElementById('title'), r=document.getElementById('right');
 let ts=72; while((r.scrollHeight>r.clientHeight+1 || t.scrollWidth>t.clientWidth+1) && ts>36){ts-=4;t.style.fontSize=ts+'px';}
}
</script>
</body></html>"""


def page_for(song, site):
    meta = [song["home_sticker"]] + ([song["record_label"].upper()] if song.get("record_label") else [])
    photo = (build.OUTPUT / song["cover_img"]).as_uri() if song.get("cover_img") else ""
    swaps = {
        "__INK__": ink_hex(song), "__PHOTO__": photo,
        "__PHOTO_X__": f"{round(song.get('photo_focus_x', 0.5) * 100)}%",
        "__PHOTO_Y__": f"{song.get('ig_photo_y', 28)}%",
        "__YEAR__": str(site["year"]), "__RANK__": str(song["rank"]),
        "__TITLE__": html.escape(song["title"]), "__ARTIST__": html.escape(song["artist"]),
        "__META__": html.escape(" · ".join(meta)),
    }
    page = TEMPLATE
    for k, v in swaps.items():
        page = page.replace(k, v)
    return page


def main():
    args = sys.argv[1:]
    site, all_songs = build.load_data()
    songs = build.live_songs(site, all_songs)
    build.add_extras(songs)
    build.make_photos(songs)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if "--all" in args:
        todo = songs
    elif args:
        wanted = {int(a) for a in args if a.isdigit()}
        todo = [s for s in songs if s["rank"] in wanted]
    else:
        todo = [s for s in songs if not (OUT_DIR / f"{s['rank']}.jpg").exists()]
    if not todo:
        print("Nothing to make: every live song already has a share card.")
        return
    work = ROOT / ".cache" / "share"
    work.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        for song in todo:
            f = work / f"{song['rank']}.html"
            f.write_text(page_for(song, site), encoding="utf-8")
            page.goto(f.as_uri())
            page.wait_for_timeout(1000)
            page.evaluate("document.fonts.ready.then(() => fit())")
            page.wait_for_timeout(300)
            out = OUT_DIR / f"{song['rank']}.jpg"
            page.screenshot(path=str(out), type="jpeg", quality=88)
            print(f"Made {out.relative_to(ROOT)}  (No. {song['rank']}: {song['title']})")
        browser.close()


if __name__ == "__main__":
    main()
