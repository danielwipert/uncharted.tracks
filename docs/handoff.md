# Handoff — Uncharted Tracks · Top 50 of 2026

**Read this first at the start of every session. Update it at the end of every session.**

Last updated: 2026-12-17

---

## 1. Where we are right now

| Item | Status |
| --- | --- |
| Live on the site | No. 50 down to No. 33 (`countdown_at: 33` in `songs.yaml`) |
| Next song | **No. 32**: Dan names the song. Then Claude makes the fact card and drafts the background (section 4). Later: second songs from Bay Faction (Year of the Dog EP) and Yuni (likely "Stress me out"). Recheck listener counts near 50K before giving the badge. If a song came out before 2026, set `release_year`. When home base is a region, Dan wants it written like a town: "North Shore, MA" (set `home_sticker` so the state shows, see No. 33). Fact-check any bio text Dan pastes before using it. Before releasing, run the "Check song links" workflow (Actions tab; set search to yes to list other versions) and fix any BROKEN or redirected link; old single links break when the album comes out, so prefer the album version. Spotify's player itself fails at random ("Page not available", or no title/artwork); the page now retries it automatically through Spotify's iFrame API, and "Spotify diagnostics" (Actions tab) shows what Spotify says about any track ID |
| Open loose ends | None. (No. 44 Anna Graves photo checked and approved by Dan on 2026-12-09.) |

### Released so far

| No. | Song | Artist |
| --- | --- | --- |
| 50 | False Start | Ellur (feat. Cai Alty) |
| 49 | good fight | min.a |
| 48 | Autofill | Holly Munro |
| 47 | Grenadine | Sorcha Richardson |
| 46 | it gets old and i get older | yeongseo |
| 45 | Two elevens | Lizzy McAlpine |
| 44 | Ashes & Smoke | Anna Graves |
| 43 | Catch Me | Ber |
| 42 | Fable | For Opal |
| 41 | Crash | Bay Faction |
| 40 | Bound to | Yuni |
| 39 | 8 Ball (Losers Gonna Win) | The Wisconaut |
| 38 | Every Moon | Ricochet Star |
| 37 | Suddenly | Susannah Joffe |
| 36 | Something Real | The Guest List |
| 35 | Born Again | Star Moles |
| 34 | Open Dreaming | Brotherkenzie |
| 33 | Place Memory | Cape Crush |

---

## 2. Key facts

- **Live site:** https://unchartedtracks.danielwipert.com (song pages at `/song/<rank>/`)
- **Repo:** danielwipert/uncharted.tracks. Every push to `main` builds and publishes through GitHub Actions to GitHub Pages.
- **DNS:** Cloudflare CNAME to danielwipert.github.io, DNS only. No `www`.
- **Ranking lives in:** Dan's Spotify ranking playlist. Dan tells Claude which song is next. He sometimes reshuffles.
- **Instagram images go to:** Google Drive folder "Top 50 of 2026 - Instagram" (folder id `1MqRbyv7gGtIQOzMWI2RQ3iNgjRikMc8R`), named like `No 42 - Fable - For Opal.png`.
- **Full decision log:** [decisions.md](decisions.md). Design spec: [spec.md](spec.md). Data setup: [track-database.md](track-database.md).

---

## 3. Rules Dan has set (don't break these)

- **Strict countdown.** No. 50 first, then 49, 48 … down to No. 1. Never out of order.
- **One song at a time**, whenever Dan has spare time.
- **Real artist photos only.** No single/album cover art as the main photo unless nothing else exists.
- **Claude can't download photos of real people.** Dan uploads the photo and says who took it.
- **"Home base", not "hometown".** Where the artist lives now. Use "Home base unknown" if we can't find it.
- **Always add where they moved from** ("via …") when an artist lives in a city people move to, like Brooklyn or Philadelphia. Dan: where they came from matters (`home_via` in `songs.yaml`).
- **Essay shape (standard since 2026-12-18, first used on No. 33):** weave in and out between Dan's voice and the band facts. Usually: open with Dan's hook, then short plain-stated facts (who they are, where, the album, the story behind the song), then close with Dan's take. Background is short, about 150 words: only what a newcomer needs; skip side players, producers, studios and old EPs unless they matter to the song. Facts are stated plainly, no opinions in them. All of Dan's words stay.
- **Claude drafts first, Dan adds his thoughts** (since 2026-12-17). Claude writes the facts and the artist's recent history (2–3 short paragraphs, every fact sourced). Dan then adds what he thinks of the song. Claude never invents an opinion for him; leave a marked gap.
- **Write the background for someone who has never heard of the artist.** Say who each person is, what each number counts ("her 44th release of any kind since 2017", not "her 44th"), and what each band, studio or magazine is. One idea per sentence.
- **Dan's part: keep his voice and opinions, but jazz up the prose** (since 2026-12-17). Don't just fix typos; add vivid verbs, imagery and rhythm so it sparkles. Never add an opinion he didn't give. Show him the new phrasing before it goes live. Keep his profanity.
- **Bandcamp link on every song** where possible (artists earn more there).
- **"Under the radar" badge** for artists under 50K Spotify monthly listeners (`UNDER_RADAR_LIMIT` in `build.py`). The number itself is never shown.
- **Don't call the site a "zine".**
- **Decisions:** one at a time, options A/B/C, one recommended. Dan answers with a single letter. Watch for "B… actually the last one" corrections.

---

## 4. Per-song workflow

1. **Fact card.** Look the song up in `data/master.csv` (keyed by `spotify_track_id`) and `data/research.csv`. Check the song's Bandcamp page with WebFetch for location, credits and the numeric `bandcamp_track_id` or `bandcamp_album_id`.
2. **Dan checks the facts** and corrects anything wrong.
3. **Claude drafts the background**: who the artist is, recent history, how the song came about. Show it with the fact card and flag anything sources disagree on.
   **Dan adds his thoughts on the song.** Claude works them in, then offers three pull quotes (A/B/C, one recommended) from Dan's own words. Dan approves or edits.
4. **Dan uploads a photo** and gives the credit. Save it as `static/img/photos/<artist-slug>.jpg`. Add `photo`, `photo_alt`, `photo_credit` (and `photo_focus_x` if the subject is off-center; `ig_photo_y: 0` if the Instagram image cuts off a face near the top; `cover_photo_y: 0` if the song page cover cuts off a head on desktop). `photos.py` applies the faded look automatically.
5. **Release it.** Lower `countdown_at` by one in `songs.yaml`. Run `python3 build.py` to check for errors.
6. **Instagram image.** `python3 tools/make_instagram.py <rank>` writes `static/instagram/<rank>.png`. Look at it (check the face isn't cropped out), send it to Dan in chat, and upload it to the Drive folder.
7. **Link-preview card.** `python3 tools/make_share_cards.py <rank>` writes `static/share/<rank>.jpg` (1200x630), which Slack, iMessage and LinkedIn show when the song's link is shared. Look at it before pushing.
7. **Log it.** Add a row to `docs/decisions.md`, then update section 1 of this file.
8. **Push.** `git -c push.negotiate=true push origin HEAD:main`, wait about a minute, then `gh run list --repo danielwipert/uncharted.tracks --limit 1` to confirm the build passed. Open the live page to check it.

A song can sit in `songs.yaml` as a hidden draft. It stays invisible until `countdown_at` reaches its rank.

---

## 5. Opening and closing a session

**Opening:**
1. Clone the repo (`git clone --depth 1 https://github.com/danielwipert/uncharted.tracks`).
2. Read this file, section 1 first.
3. Tell Dan where things stand and what the next song needs.

**Closing (before the session ends, even if a song is only half done):**
1. Save any half-finished song as a hidden draft in `songs.yaml`.
2. Update section 1 of this file: what's live, what's next, what's still missing, any loose ends.
3. Change the "Last updated" date at the top.
4. Commit and push.
