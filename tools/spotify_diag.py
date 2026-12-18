"""Print everything Spotify's API says about some tracks (for debugging players and links).
Usage (in Actions): python tools/spotify_diag.py ID1,ID2,...
"""
import os, sys, base64, json, requests
cid, secret = os.environ["SPOTIFY_CLIENT_ID"], os.environ["SPOTIFY_CLIENT_SECRET"]
basic = base64.b64encode(f"{cid}:{secret}".encode()).decode()
tok = requests.post("https://accounts.spotify.com/api/token", headers={"Authorization": f"Basic {basic}"},
                    data={"grant_type": "client_credentials"}, timeout=30).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
def get(path, **params):
    r = requests.get("https://api.spotify.com/v1/" + path, headers=H, params=params, timeout=30)
    return r.status_code, (r.json() if r.content else {})
for tid in sys.argv[1].split(","):
    print("=" * 70); print("TRACK", tid)
    for market in (None, "US", "GB", "DE"):
        st, t = get(f"tracks/{tid}", **({"market": market} if market else {}))
        if st != 200:
            print(f"  market={market}: HTTP {st} {t}"); continue
        print(f"  market={market}: name={t['name']!r} playable={t.get('is_playable')} restrictions={t.get('restrictions')} "
              f"linked_from={t.get('linked_from',{}).get('id')} id={t['id']} markets={len(t.get('available_markets',[]) or [])} preview={bool(t.get('preview_url'))}")
    st, t = get(f"tracks/{tid}")
    if st == 200:
        a = t["album"]
        print(f"  album={a['name']!r} id={a['id']} type={a['album_type']} release={a['release_date']} album_markets={len(a.get('available_markets',[]) or [])}")
        sa, al = get(f"albums/{a['id']}")
        if sa == 200:
            print(f"  label={al.get('label')!r} copyrights={[c['text'] for c in al.get('copyrights',[])]}")
        for ar in t["artists"]:
            s2, art = get(f"artists/{ar['id']}")
            print(f"  artist={ar['name']!r} id={ar['id']} http={s2} url={art.get('external_urls',{}).get('spotify') if s2==200 else art}")
    for kind in ("track",):
        r = requests.get(f"https://open.spotify.com/oembed?url=https://open.spotify.com/track/{tid}", timeout=30)
        print(f"  oembed HTTP {r.status_code}: {r.text[:200]}")
        r = requests.get(f"https://open.spotify.com/embed/track/{tid}", timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        body = r.text
        print(f"  embed page HTTP {r.status_code}, length {len(body)}, has 'Page not available'={'Page not available' in body}, title={body[body.find('<title>')+7:body.find('</title>')][:120]!r}")
        r = requests.get(f"https://open.spotify.com/track/{tid}", timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        body = r.text
        print(f"  track page HTTP {r.status_code}, title={body[body.find('<title>')+7:body.find('</title>')][:120]!r}")
