"""Check every published song's listening links.

Runs in GitHub Actions ("Check song links"). For each song in songs.yaml:
  - Spotify: asks Spotify's API if the track exists and plays in the US.
    If it doesn't, searches Spotify for the current version.
  - Apple Music: asks Apple's lookup service if the song ID exists.
  - YouTube: asks YouTube's oEmbed service if the video exists.
  - Bandcamp: loads the page and checks it opens.
Prints a report (also shown on the run's summary page).
"""
import os, re, sys, base64, urllib.parse
import requests, yaml

UA = {"User-Agent": "Mozilla/5.0 (uncharted.tracks link checker)"}
lines = []
def out(text=""):
    print(text); lines.append(text)

def spotify_token():
    cid, secret = os.environ["SPOTIFY_CLIENT_ID"], os.environ["SPOTIFY_CLIENT_SECRET"]
    basic = base64.b64encode(f"{cid}:{secret}".encode()).decode()
    r = requests.post("https://accounts.spotify.com/api/token", headers={"Authorization": f"Basic {basic}"},
                      data={"grant_type": "client_credentials"}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]

def check_spotify(song, tok):
    url = song.get("spotify_url")
    if not url:
        return "none"
    m = re.search(r"track/([A-Za-z0-9]+)", url)
    h = {"Authorization": f"Bearer {tok}"}
    r = requests.get(f"https://api.spotify.com/v1/tracks/{m.group(1)}", params={"market": "US"}, headers=h, timeout=30)
    if r.status_code != 200:
        verdict = f"BROKEN (Spotify says {r.status_code})"
    else:
        t = r.json()
        name = t["name"]; who = ", ".join(a["name"] for a in t["artists"])
        playable = t.get("is_playable", True)
        linked = t.get("linked_from")
        verdict = f"{'OK' if playable else 'NOT PLAYABLE'}: \"{name}\" by {who} (album: {t['album']['name']}, {t['album']['release_date']})"
        if linked:
            verdict += f" [Spotify redirects to new ID {t['id']}]"
        if playable and not linked and not os.environ.get("ALWAYS_SEARCH"):
            return verdict
    # Look for the current version.
    q = f'track:"{song["title"]}" artist:"{song["artist"].split(" feat.")[0]}"'
    s = requests.get("https://api.spotify.com/v1/search", params={"q": q, "type": "track", "market": "US", "limit": 5},
                     headers=h, timeout=30)
    if s.ok:
        for t in s.json()["tracks"]["items"]:
            verdict += f"\n      candidate: https://open.spotify.com/track/{t['id']}  \"{t['name']}\" by {', '.join(a['name'] for a in t['artists'])} (album: {t['album']['name']}, {t['album']['release_date']}, playable={t.get('is_playable')})"
    return verdict

def check_apple(song):
    url = song.get("apple_music_url")
    if not url:
        return "none"
    m = re.search(r"[?&]i=(\d+)", url) or re.search(r"/song/(?:[^/]+/)?(\d+)", url) or re.search(r"/album/(?:[^/]+/)?(\d+)", url)
    if not m:
        return f"CAN'T READ ID in {url}"
    r = requests.get("https://itunes.apple.com/lookup", params={"id": m.group(1), "country": "US"}, headers=UA, timeout=30)
    res = r.json().get("results", []) if r.ok else []
    if res:
        x = res[0]
        return f"OK: \"{x.get('trackName') or x.get('collectionName')}\" by {x.get('artistName')}"
    v = f"BROKEN (Apple has no item {m.group(1)})"
    q = requests.get("https://itunes.apple.com/search", params={"term": f"{song['artist']} {song['title']}", "entity": "song", "country": "US", "limit": 5}, headers=UA, timeout=30)
    for x in (q.json().get("results", []) if q.ok else []):
        v += f"\n      candidate: {x.get('trackViewUrl','').split('&uo')[0]}  \"{x.get('trackName')}\" by {x.get('artistName')} ({x.get('collectionName')})"
    return v

def check_youtube(song):
    url = song.get("youtube_url")
    if not url:
        return "none"
    r = requests.get("https://www.youtube.com/oembed", params={"url": url, "format": "json"}, headers=UA, timeout=30)
    if not r.ok:
        return f"BROKEN (YouTube says {r.status_code})"
    j = r.json()
    return f"OK: \"{j.get('title')}\" ({j.get('author_name')})"

def check_bandcamp(song):
    url = song.get("bandcamp_url")
    if not url:
        return "none"
    r = requests.get(url, headers=UA, timeout=30)
    if not r.ok:
        return f"BROKEN ({r.status_code})"
    t = re.search(r"<title>(.*?)</title>", r.text, re.S)
    return f"OK: {t.group(1).strip() if t else url}"

def main():
    data = yaml.safe_load(open("songs.yaml", encoding="utf-8"))
    live_from = data["site"].get("countdown_at", 1)
    songs = sorted([s for s in data["songs"] if s["rank"] >= live_from], key=lambda s: -s["rank"])
    tok = spotify_token()
    problems = 0
    for s in songs:
        out(f"No. {s['rank']} {s['title']} | {s['artist']}")
        for label, fn in (("Spotify", lambda x: check_spotify(x, tok)), ("Apple", check_apple),
                          ("YouTube", check_youtube), ("Bandcamp", check_bandcamp)):
            try:
                v = fn(s)
            except Exception as e:
                v = f"ERROR {e}"
            if not (v.startswith("OK") or v == "none"):
                problems += 1
            out(f"   {label:9} {v}")
        out()
    out(f"Problems found: {problems}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("```\n" + "\n".join(lines) + "\n```\n")

if __name__ == "__main__":
    main()
