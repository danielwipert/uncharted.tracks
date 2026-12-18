"""Build the Top 50 site.

What this script does, step by step:
  1. Reads every song from songs.yaml.
  2. Checks each song has the fields the pages need.
  3. Makes the faded-polaroid copies of each song photo (see photos.py).
  4. Fills in the HTML templates (in the templates/ folder) with that data.
  5. Writes the finished website into the _site/ folder.
  6. Copies the static files (CSS, images) next to it.

Run it from this folder with:
    python build.py
"""

import csv
import hashlib
import re
import shutil
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

from photos import make_treated_photos

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "songs.yaml"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUTPUT = ROOT / "_site"
PHOTO_CACHE = ROOT / ".cache" / "photos"
MASTER_FILE = ROOT / "data" / "master.csv"

# "Under the radar" badge: artists below this many Spotify monthly listeners.
UNDER_RADAR_LIMIT = 50_000
WEAR_TEXTURE = STATIC / "img" / "wear.png"

# Every song must have these. Anything else (photo, songwriters...) is optional.
REQUIRED_FIELDS = [
    "rank", "slug", "title", "artist", "home_base", "record_label",
    "release_month", "essay",
]


def load_data():
    """Read songs.yaml and return the site settings and the songs (sorted 50 -> 1)."""
    with open(DATA_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    songs = sorted(data.get("songs") or [], key=lambda s: s["rank"], reverse=True)
    return data["site"], songs


def live_songs(site, songs):
    """The countdown: only songs ranked at or above countdown_at are live.
    The rest are left out of the build completely, so nothing leaks."""
    live_from = site.get("countdown_at", 1)
    return [s for s in songs if s["rank"] >= live_from]


def make_slots(site, live):
    """One slot per rank, No. 50 down to No. 1: the live song, or a sealed
    'coming soon' placeholder that carries only its number."""
    by_rank = {s["rank"]: s for s in live}
    slots = []
    for i, rank in enumerate(range(site["list_size"], 0, -1)):
        slot = by_rank.get(rank) or {"rank": rank, "sealed": True, "ink": ink_for(rank)}
        slot["tilt"] = TILTS[i % len(TILTS)]
        slots.append(slot)
    return slots


def ink_for(rank):
    """Each song gets one print-shop ink, rotating by rank (No. 50 = red, 49 = mustard, ...)."""
    return f"var(--ink-{INKS[(50 - rank) % len(INKS)]})"


def check_songs(songs):
    """Stop with a clear message if a song is missing something or two songs share a rank."""
    problems = []
    seen_ranks = set()
    for song in songs:
        name = song.get("title", "(untitled song)")
        for field in REQUIRED_FIELDS:
            if not song.get(field):
                problems.append(f"'{name}' is missing '{field}'")
        if song.get("rank") in seen_ranks:
            problems.append(f"Rank {song.get('rank')} is used more than once")
        seen_ranks.add(song.get("rank"))
        if song.get("photo") and not (STATIC / song["photo"]).exists():
            problems.append(f"'{name}' photo not found: static/{song['photo']}")
    if problems:
        raise SystemExit("songs.yaml needs fixing:\n  - " + "\n  - ".join(problems))


def spotify_embed(url):
    """Turn a normal Spotify song link into its player link."""
    m = re.search(r"open\.spotify\.com/(?:intl-[a-z]+/)?(track|album)/([A-Za-z0-9]+)", url or "")
    return f"https://open.spotify.com/embed/{m.group(1)}/{m.group(2)}" if m else ""


def apple_embed(url):
    """Turn a normal Apple Music link into its player link."""
    if url and "music.apple.com" in url:
        return url.replace("https://music.apple.com", "https://embed.music.apple.com")
    return ""


def youtube_embed(url):
    """Turn a normal YouTube link into its player link."""
    m = re.search(r"(?:youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{11})", url or "")
    return f"https://www.youtube-nocookie.com/embed/{m.group(1)}" if m else ""


def bandcamp_embed(track_id, album_id=None):
    """Bandcamp's player needs the track's number (from its Share/Embed code).
    A one-track release that Bandcamp files as an "album" uses album_id instead."""
    if not track_id and not album_id:
        return ""
    which = f"track={track_id}" if track_id else f"album={album_id}"
    return (f"https://bandcamp.com/EmbeddedPlayer/{which}/size=large/"
            "bgcol=f2ede3/linkcol=f46f52/tracklist=false/artwork=small/transparent=true/")


def listen_rows(song):
    """The rows of the cassette insert, in order. Services without a link are skipped.
    'embed' = plays on the page when tapped; no embed = opens the service instead."""
    services = [
        ("Bandcamp", song.get("bandcamp_url"), bandcamp_embed(song.get("bandcamp_track_id"), song.get("bandcamp_album_id")), 120, "buy it", True),
        # spotify_embed: false = Spotify won't show its mini player for this song, so the row opens Spotify instead.
        ("Spotify", song.get("spotify_url"), spotify_embed(song.get("spotify_url")) if song.get("spotify_embed", True) else "", 152,
         "" if song.get("spotify_embed", True) else "opens app", False),
        ("Apple Music", song.get("apple_music_url"), apple_embed(song.get("apple_music_url")), 175, "", False),
        ("YouTube", song.get("youtube_url"), youtube_embed(song.get("youtube_url")), 0, "video", False),
        ("YouTube Music", song.get("youtube_music_url"), "", 0, "opens app", False),
    ]
    rows = []
    for name, url, embed, height, note, highlight in services:
        if url:
            rows.append({"code": f"A{len(rows) + 1}", "name": name, "url": url, "embed": embed,
                         "height": height, "note": note, "highlight": highlight})
    return rows


def smart_quotes(text):
    """Turn typewriter quotes into proper curly ones: "x" -> “x”, it's -> it’s."""
    if not isinstance(text, str):
        return text
    text = re.sub(r'(^|[\s(\[{—–-])"', r'\1“', text)
    text = text.replace('"', '”')
    text = re.sub(r"(^|[\s(\[{—–-])'", r"\1‘", text)
    return text.replace("'", "’")


TEXT_FIELDS = ["title", "artist", "essay", "pull_quote", "quote", "segue", "photo_alt"]


def record_title_lines(title, max_chars=16):
    """Split a long title into two lines so it fits inside the record label."""
    if len(title) <= max_chars:
        return [title]
    words = title.split()
    best = [title]
    best_gap = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        gap = abs(len(a) - len(b))
        if best_gap is None or gap < best_gap:
            best, best_gap = [a, b], gap
    return best


def load_listeners():
    """Monthly listeners for each Spotify track, from the track database."""
    if not MASTER_FILE.exists():
        return {}
    with open(MASTER_FILE, encoding="utf-8") as f:
        return {r["spotify_track_id"]: r.get("monthly_listeners", "") for r in csv.DictReader(f)}


def is_under_radar(song, listeners):
    """True if the artist has fewer than UNDER_RADAR_LIMIT monthly listeners.
    A song can force it either way with 'under_the_radar: true/false' in songs.yaml."""
    if "under_the_radar" in song:
        return bool(song["under_the_radar"])
    m = re.search(r"track/([A-Za-z0-9]+)", song.get("spotify_url") or "")
    count = listeners.get(m.group(1), "") if m else ""
    return count.isdigit() and int(count) < UNDER_RADAR_LIMIT


def add_extras(songs):
    """Add the things templates need that aren't typed in by hand."""
    listeners = load_listeners()
    for song in songs:
        song["under_radar"] = is_under_radar(song, listeners)
        for field in TEXT_FIELDS:
            song[field] = smart_quotes(song.get(field))
    for i, song in enumerate(songs):
        # Split the essay into paragraphs at each blank line.
        song["paragraphs"] = [" ".join(p.split()) for p in song["essay"].split("\n\n") if p.strip()]
        # Previous = the song before it in the countdown (higher rank number).
        # Next = the song after it (lower rank number, closer to No. 1).
        song["prev"] = songs[i - 1] if i > 0 else None
        song["next"] = songs[i + 1] if i < len(songs) - 1 else None
        # The newest live song points at the sealed one after it.
        song["coming_next"] = song["rank"] - 1 if song["next"] is None and song["rank"] > 1 else None
        song["url"] = f"song/{song['rank']}/"
        # Home base = where the artist is based now. "New York, NY" -> "New York" (fits on the record sticker).
        song["home_base_short"] = song["home_base"].split(",")[0].strip()
        song["record_title_lines"] = record_title_lines(song["title"])
        if song["home_base"].strip().lower() == "unknown":
            song["home_line"] = "Home base unknown"          # File Under list
            song["home_sticker"] = "HOME BASE UNKNOWN"       # record sticker, Instagram image
        elif song.get("home_via"):
            # "Los Angeles via Philadelphia": where they are now, and where they came from.
            song["home_line"] = f"Based in {song['home_base_short']}, via {song['home_via']}"
            song.setdefault("home_sticker", f"{song['home_base_short'].upper()} VIA {song['home_via'].upper()}")
        else:
            song.setdefault("home_line", f"Based in {song['home_base']}")
            song.setdefault("home_sticker", f"BASED IN {song['home_base_short'].upper()}")
        song["listen"] = listen_rows(song)
        # Wide link-preview card made by tools/make_share_cards.py, if there is one.
        song["share_img"] = f"static/share/{song['rank']}.jpg" if (Path(__file__).parent / "static" / "share" / f"{song['rank']}.jpg").exists() else None
        # Each polaroid on the wall leans a little, in a repeating pattern.
        song["tilt"] = TILTS[i % len(TILTS)]
        # Each song gets one print-shop ink, rotating by rank (No. 50 = red, 49 = mustard, ...).
        song["ink"] = ink_for(song["rank"])


INKS = ["red", "mustard", "teal", "pink", "cobalt", "olive", "tangerine", "sky", "violet", "mint"]

TILTS = ["-2.5deg", "2deg", "1.5deg", "-1.5deg", "-3deg", "2.5deg", "1deg", "-2deg"]


def group_for_home(songs):
    """Split the songs into groups of ten for the wall (No. 50-41, 40-31, ...)
    and the top 10, which gets its own bigger section."""
    parts = []
    for top in range(50, 10, -10):
        group = [s for s in songs if top - 9 <= s["rank"] <= top]
        if group:
            parts.append({"id": f"p{top}", "label": f"{top}–{top - 9}", "songs": group})
    top_ten = [s for s in songs if s["rank"] <= 10]
    return parts, top_ten


def make_photos(songs):
    """Bake the faded-polaroid copies of every song photo."""
    out_dir = OUTPUT / "static" / "img" / "treated"
    for song in songs:
        if not song.get("photo"):
            song["cover_img"] = song["square_img"] = None
            continue
        names = make_treated_photos(
            STATIC / song["photo"], out_dir, song["slug"], WEAR_TEXTURE, PHOTO_CACHE,
            focus_y=song.get("photo_focus_y", 0.25),
            focus_x=song.get("photo_focus_x", 0.5),
        )
        song["cover_img"] = f"static/img/treated/{names['cover']}"
        song["square_img"] = f"static/img/treated/{names['square']}"


def report_missing(songs):
    """Print (but don't stop for) things still to fill in."""
    for song in songs:
        todo = []
        if not song.get("photo"):
            todo.append("photo")
        if not song["listen"]:
            todo.append("listening links")
        elif song.get("bandcamp_url") and not (song.get("bandcamp_track_id") or song.get("bandcamp_album_id")):
            todo.append("bandcamp_track_id (so Bandcamp plays on the page)")
        if "[" in song["essay"]:
            todo.append("writing")
        if todo:
            print(f"  No. {song['rank']} {song['title']}: still needs {', '.join(todo)}")


def build():
    site, all_songs = load_data()
    songs = live_songs(site, all_songs)
    check_songs(songs)
    add_extras(songs)

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html"]),
    )
    # A fingerprint of the stylesheet, so browsers load fresh styles whenever they change.
    env.globals["radar_limit"] = f"{UNDER_RADAR_LIMIT:,}"
    env.globals["css_version"] = hashlib.md5((STATIC / "css" / "site.css").read_bytes()).hexdigest()[:8]

    # Start from an empty output folder each time.
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()

    # CSS, images, etc. (copied first so treated photos land beside them).
    shutil.copytree(STATIC, OUTPUT / "static")
    make_photos(songs)

    # Home page.
    parts, top_ten = group_for_home(make_slots(site, songs))
    home = env.get_template("home.html").render(
        site=site, songs=songs, parts=parts, top_ten=top_ten, total=site["list_size"], root="")
    (OUTPUT / "index.html").write_text(home, encoding="utf-8")

    # One page per song, at _site/song/<rank>/index.html
    song_template = env.get_template("song.html")
    for song in songs:
        page_dir = OUTPUT / "song" / str(song["rank"])
        page_dir.mkdir(parents=True)
        html = song_template.render(site=site, song=song, total=site["list_size"], root="../../")
        (page_dir / "index.html").write_text(html, encoding="utf-8")

    # "Under the radar" page: every live song by an artist under 50K monthly listeners.
    radar_dir = OUTPUT / "under-the-radar"
    radar_dir.mkdir()
    radar_songs = [s for s in songs if s["under_radar"]]
    html = env.get_template("radar.html").render(
        site=site, songs=radar_songs, total=site["list_size"], root="../")
    (radar_dir / "index.html").write_text(html, encoding="utf-8")

    # Tells GitHub Pages to serve the files as-is.
    (OUTPUT / ".nojekyll").write_text("", encoding="utf-8")

    # While it's a hidden preview, ask search engines to stay away.
    robots = "User-agent: *\nDisallow: /\n" if site.get("hidden_preview") else "User-agent: *\nAllow: /\n"
    (OUTPUT / "robots.txt").write_text(robots, encoding="utf-8")

    print(f"Built {len(songs)} song pages + home page into {OUTPUT.name}/")
    if songs:
        print(f"  Live: No. {songs[0]['rank']} down to No. {songs[-1]['rank']}. The rest are sealed.")
    else:
        print("  Nothing live yet: every polaroid is sealed.")
    waiting = len(all_songs) - len(songs)
    if waiting:
        print(f"  {waiting} song(s) in songs.yaml are waiting their turn (not built).")
    report_missing(songs)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build the Top 50 site.")
    parser.add_argument("--data", help="use a different songs file (for testing)")
    parser.add_argument("--out", help="write the site to a different folder (for testing)")
    args = parser.parse_args()
    if args.data:
        DATA_FILE = Path(args.data)
    if args.out:
        OUTPUT = Path(args.out)
    build()
