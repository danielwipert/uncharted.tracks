# Decision log

| Date | Decision | Why | Where it lives |
| --- | --- | --- | --- |
| 2026-09-30 | Custom website instead of Instagram / Medium | More expressive; built to explore | spec §1 |
| 2026-09-30 | Mobile first | Most visitors arrive from Instagram on a phone | spec §8 |
| 2026-09-30 | Players load on tap (Spotify + Apple Music) | Keeps pages fast | spec §5 |
| 2026-11-08 | Drop the radio-dial concept | Felt too kitschy | spec §1 |
| 2026-11-08 | Indie music magazine with zine touches | Smooth UX plus creative spark | spec §3 |
| 2026-11-08 | Own look, not the Social Studio design system | This site has its own identity | spec §3 |
| 2026-11-08 | Keep the record label as a small tilted sticker | Holds the must-have info (label, hometown) on-theme | spec §5 |
| 2026-11-08 | Song page opens like a magazine cover (headline on the photo) | Visitors see the song and headline right away | spec §5 |
| 2026-11-08 | Fixed bottom bar for prev / all / next | Always in thumb reach on a phone | spec §2 |
| 2026-11-08 | Home page is a polaroid collage wall | Most zine-like; picked from three mocked directions | spec §4 |
| 2026-11-08 | Song titles handwritten in marker, artist typed | Real-polaroid feel that stays readable | spec §4 |
| 2026-11-08 | Even two-column grid; top 10 one per row | Easy to scan; the top 10 gets more weight | spec §4 |
| 2026-11-08 | Compact masthead plus a short editor's note | Adds Dan's voice without pushing the wall down | spec §4 |
| 2026-11-08 | Top 3 start as blank "developing" polaroids | On-theme spoiler protection | spec §4 |
| 2026-11-08 | Tablet/desktop: same pieces, more room | Keeps the design; mobile stays the priority | spec §4–5 |
| 2026-11-08 | Red spot color for the UI; photos get their own treatment | Red works for numbers and tags, not on photos | spec §3 |
| 2026-11-08 | Photo treatment: hybrid fade + light blue-violet tint, worn texture | Looks like a real print aged for years; based on how real prints fade | spec §3 |
| 2026-11-08 | Build with Python + Jinja2 | Dan's language; matches other projects | spec §7 |
| 2026-11-08 | Song data in one YAML file | Easiest to write essays by hand | spec §6 |
| 2026-11-08 | GitHub Actions builds and publishes automatically | Matches other projects; no manual builds | spec §7 |
| 2026-11-08 | Photo look baked into images by Python, not applied live in the browser | Fast on every phone, same in every browser, tweakable in Python | photos.py |
| 2026-11-08 | Publish as a hidden preview (GitHub Pages, kept out of search) | Check it on a real phone before launch | songs.yaml `hidden_preview` |
| 2026-11-08 | Up to five listening links: Bandcamp, Spotify, Apple Music, YouTube, YouTube Music | Cover every audience; Bandcamp pays artists best | spec §5 |
| 2026-11-08 | Listening links shown as a cassette insert, Bandcamp first | Most zine-like; puts Bandcamp at the top | spec §5 |
| 2026-11-08 | Magazine extras (Listen for, File next to, segue) as taped notes | Matches the tape and polaroids on the page | spec §5 |
| 2026-11-08 | Replace "Listen for" and "File next to" with one "In their own words" artist quote | Too much information on the page; the artist's voice adds more | spec §5 |
| 2026-11-11 | Songwriters move off the record into the FILE UNDER list | Long credits didn't fit on the record label | templates/song.html |
| 2026-11-11 | Cover shows only rank, photo and song card; genre tag and headline removed (replaces the 2026-11-08 "headline on the photo" decision) | Cleaner cover; Dan's writing leads | templates/song.html |
| 2026-11-11 | Essay moves up to where the standfirst was, above the record; standfirst dropped | Writing first, at the top of the right column on desktop | templates/song.html |
| 2026-11-11 | Keep Reading cards show the artist under each song title | Easier to tell songs apart | templates/song.html |
| 2026-11-11 | Uncharted Tracks is the publication; the Top 50 is this year's issue. Black "UNCHARTED TRACKS" nameplate above TOP 50 / OF 2026 on the home page; small "UNCHARTED TRACKS" label over "TOP 50 '26" on song pages; brand in every page title and footer | Builds the brand that will own the URL, and carries over to future years | songs.yaml `site.brand`; templates |
| 2026-11-11 | Spot red softened a smidge: #FF5A36 → #F46F52 (less saturated, slightly lighter) | Full-strength red felt a bit loud across the page | static/css/site.css `--spot` |
| 2026-11-11 | 10-ink "print-shop" palette: red, mustard, teal, pink, cobalt, olive, tangerine, sky, violet, mint, all as soft as the red | More color while staying one set; fits the indie-magazine look | static/css/site.css `--ink-*` |
| 2026-11-11 | One ink per song, rotating by rank (No. 50 red, 49 mustard, 48 teal, ...): its polaroid sticker and photo placeholder, plus its song card, big rank, record label, drop cap, end mark and quote mark | Each song feels like its own spread; color carries from wall to page | build.py `INKS`; `--song` |
| 2026-11-11 | Red stays fixed on the site's frame (header tags, Tap a photo, jump buttons, bottom bar, Bandcamp row); "Next up" card shows the next song's ink | Red becomes the Uncharted Tracks signature color | static/css/site.css |
| 2026-11-26 | Track database: Python-owned master data set (data/master.csv) + Dan's own working sheet, linked by Spotify track ID | Clean, computer-readable facts kept apart from editorial work | data/master.csv; docs/track-database.md |
| 2026-11-26 | Fill the master from the Spotify API first, then MusicBrainz (by ISRC), research agents for leftovers | Spotify no longer gives label/followers; MusicBrainz is free and fills label, hometown, songwriters | tools/pull_spotify.py |
| 2026-11-26 | Audience number: monthly listeners only (from public Spotify artist pages); followers dropped | Not in the API; followers aren't on the public page | docs/track-database.md |
| 2026-11-26 | Site build merges master facts + working-sheet fields by track ID into songs.yaml; working sheet wins | Facts stay clean, Dan's fixes always win | (merge step, to build) |
| 2026-12-05 | Strict countdown release: No. 50 first, one song at a time, whenever a song is ready | Builds suspense; fits a busy schedule | songs.yaml `countdown_at`; build.py |
| 2026-12-05 | Unreleased songs are sealed "??" polaroids with only their number; no page is built for them | Nothing can leak by guessing a link or reading the code | templates/home.html |
| 2026-12-05 | A song can go up with the dotted placeholder and get its photo later | Get songs up fast while photos are requested | songs.yaml |
| 2026-12-05 | No. 50: "False Start" by Ellur feat. Cai Alty (Halifax, England; Dance to the Radio; written by Ellur and Cai Alty) | First song of the countdown | songs.yaml |
| 2026-12-05 | Remove the crease from the worn-print texture (dust, scratches and chewed edges stay) | The crease cut across faces | static/img/wear.png |
| 2026-12-05 | Polish pass: curly quotes everywhere, photo caption shows only the credit, boxed drop cap, more room above the big rank number, dashed "coming soon" cards and bar slot | Cleaner, more finished look before going public | static/css/site.css; build.py; templates/song.html |
| 2026-12-05 | Treated photo file names carry a fingerprint | Browsers always load the newest photo treatment | photos.py |
| 2026-12-05 | Site address: unchartedtracks.danielwipert.com (Cloudflare CNAME to danielwipert.github.io, DNS only; set in GitHub Pages settings) | Uses a domain Dan already owns; no new domain to buy | Cloudflare DNS; GitHub Pages settings |
| 2026-12-05 | Go public with No. 50 (hidden_preview off) | Start posting now; the editors note tells people to check back | songs.yaml |
| 2026-12-05 | "Hometown" becomes "Home base": where the artist is based now, not where they are from. Record sticker reads BASED IN …; File Under reads "Based in …" | Dan cares where artists are now | songs.yaml `home_base`; templates/song.html |
| 2026-12-05 | No. 49: "good fight" by min.a (based in New York, NY; self-released; written by min.a and Gloria Kaiyi; photo by Myu Inoue) | Second song of the countdown | songs.yaml |
| 2026-12-05 | "Under the radar" badge on the song cover for artists under 10K Spotify monthly listeners; automatic from data/master.csv, number never shown; can be forced with under_the_radar: true/false | Spotlights the smallest artists, the point of Uncharted Tracks | build.py `UNDER_RADAR_LIMIT`; templates/song.html |
| 2026-12-05 | No. 48: "Autofill" by Holly Munro (based in Dublin, Ireland; self-released; written by Holly Munro; photo by Niamh Barry; Under the radar) | Third song of the countdown | songs.yaml |
| 2026-12-05 | Under the Radar page (/under-the-radar/): a filtered wall of every released song by an artist under 10K monthly listeners; the badge on each song page links to it; sealed songs never appear | Lets people browse just the smallest artists | templates/radar.html; build.py |
| 2026-12-05 | No. 47: "Grenadine" by Sorcha Richardson (based in Dublin, Ireland; Faction Records; written by Sorcha Richardson; photo by Rich Gilligan) | Fourth song of the countdown | songs.yaml |
| 2026-12-05 | Mobile pass + link previews: all five jump buttons fit on small phones, smaller record sticker under 400px, 44px back link; every page has a full link-preview card (song pages show the song photo, others a branded share image) | Site is about to be shared on Facebook, Instagram and texts | templates/*.html; static/img/share.png (tools/make_share_card.py) |
| 2026-12-05 | Instagram post image per song: 1080x1350 split layout (faded photo, big rank in song ink, title, artist, home base, label, pull quote, Under the radar stamp); made by tools/make_instagram.py, saved to static/instagram/<rank>.png and sent in chat each release | One killer image per song for Instagram | tools/make_instagram.py; static/instagram/ |
| 2026-12-06 | No. 46: "it gets old and i get older" by yeongseo (home base unknown; self-released; written by yeongseo; single artwork courtesy of yeongseo). Pages and Instagram image show "Home base unknown" when home_base is Unknown | Fifth song of the countdown | songs.yaml; build.py |
| 2026-12-06 | Long titles: polaroid titles keep clear of the rank sticker (wrap instead); record label splits long titles onto two lines | "it gets old and i get older" was covered by the sticker and ran off the record | static/css/site.css; build.py; templates/song.html |
| 2026-12-06 | No. 45: "Two elevens" by Lizzy McAlpine (based in Los Angeles via Philadelphia; Indigo Blue/RCA; written by Lizzy McAlpine; photo courtesy of RCA Records; no Bandcamp row since the song is not there). New optional fields home_via and home_sticker | Sixth song of the countdown; "via" shows where artists came from | songs.yaml; build.py |
| 2026-12-06 | No. 44: "Ashes & Smoke" by Anna Graves (based in Minnesota; Rounder Records; written by Anna Graves and Davis Naish). Live with placeholder photo. Bandcamp one-track "albums" play via bandcamp_album_id | Seventh song; ranking reshuffled so Ber moves to No. 43 | songs.yaml; build.py |
| 2026-12-06 | No. 43: "Catch Me" by Ber (based in Minneapolis, sticker "BASED IN MPLS"; Nettwerk; written by Berit Dybing and Austin Ward; swear kept in essay and pull quote). New photo_focus_x for off-center subjects | Eighth song of the countdown | songs.yaml; photos.py |
| 2026-12-06 | Under the radar cutoff raised from 10K to 50K Spotify monthly listeners; the number lives once in build.py (UNDER_RADAR_LIMIT) and pages read it from there. Ellur (No. 50) and min.a (No. 49) now get the badge | Dan wanted a wider net for small artists | build.py; templates |
| 2026-12-08 | No. 42: "Fable" by For Opal (based in New York; self-released; written by Sohvi Nwanokwale, Preston Kra, Max Hollenbeck and Jack Manning; photo by Tori McGraw). First essay with band facts woven in, from the Off the Record Press interview | Ninth song of the countdown; Dan asked for more context on the band | songs.yaml |
| 2026-12-09 | Handoff doc added (docs/handoff.md) plus CLAUDE.md telling each session to read it first and update it last. No. 44 Anna Graves photo approved by Dan | Open and close every session from one place | docs/handoff.md; CLAUDE.md; README.md |
| 2026-12-09 | No. 41: "Crash" by Bay Faction (based in Boston; VERSION III; April, from the Year of the Dog EP; written by James McDermott; photo by Jennifer Usovicz, 2015). Bandcamp row links the band page since the song is not on Bandcamp. First band with two songs in the list, both from this EP | Tenth song of the countdown | songs.yaml |
| 2026-12-11 | No. 40: "Bound to" by Yuni (based in Melbourne; self-released; written by Srishti Chhaya; photo courtesy of Yuni; Spotify, Apple Music and YouTube; no Bandcamp). Furtado comparison tied to Whoa, Nelly! and Loose. New optional ig_photo_y moves the Instagram crop (0 = top, default 28) | Eleventh song; second artist with two songs in the list | songs.yaml; tools/make_instagram.py |
| 2026-12-11 | No. 40 cover pinned to the top of the photo (new optional cover_photo_y, 0 = top) so wide screens trim only the bottom and her head shows | Dan saw her head cut off on the song page | templates/song.html; songs.yaml |
| 2026-12-15 | No. 39: "8 Ball (Losers Gonna Win)" by The Wisconaut (home base unknown, since Bandcamp lists Syracuse from his 2016 college days; BRA Sounds; April 2026, album County XX; written by Andrew Idarraga and Ryan Lehner; photo courtesy of The Wisconaut). Essay adds facts: Idarraga is a Wisconsin native who started the project at Syracuse University in 2016; BRA = Bong Recreation Area | Twelfth song | songs.yaml |
| 2026-12-15 | No. 39: Under the radar badge removed. The Wisconaut now has 59K Spotify monthly listeners (was 48K when pulled Nov 27), over the 50K cutoff. Updated by hand in data/master.csv | Dan spotted it | data/master.csv |
| 2026-12-15 | No. 38: "Every Moon" by Ricochet Star (based in Atlanta; self-released; January 2026, from the Every Moon release, single was Dec 2025; written by Nick Beaty, Lucas Daniel Jones and Nathaniel Blake Gamel; photo by Elena de Soto). Essay compares it to Airiel (spelling fixed from "Ariel") and Molten Young Lovers (2017) | Thirteenth song | songs.yaml |
| 2026-12-15 | No. 37: "Suddenly" by Susannah Joffe (based in Brooklyn via Austin; broke.; September 2026; written by Susannah Joffe; photo by Summer Schantz; no badge, 2.1M listeners). Bio facts checked against sources; unverified claims from the overview Dan pasted were left out | Fourteenth song; biggest artist on the list so far | songs.yaml |
| 2026-12-15 | No. 36: "Something Real" by The Guest List (based in Manchester; Artist Theory; February 2026; written by Cai Alty, who is also featured on No. 50; photo by Ewan Ogden; no badge, 158.7K). Essay notes XFM (now Radio X) | Fifteenth song | songs.yaml |
| 2026-12-15 | Standing rule: when an artist lives in a city people move to (Brooklyn, Philadelphia and so on), always show where they came from with home_via. Dan: "Someone from New Hampshire is very different than someone from Delaware." | Dan asked | docs/handoff.md |
| 2026-12-15 | No. 38 essay: Airiel reference changed from Molten Young Lovers (2017) to "In Your Room" (recorded summer 2003, released Jan 20, 2004 on Winks & Kisses: Melted, per MusicBrainz and Discogs). Pull quote unchanged, so the Instagram image stays | Dan asked | songs.yaml |
| 2026-12-17 | Claude drafts each post first, focused on facts and the artist's recent history; Dan then adds his thoughts on the song | Dan asked | docs/handoff.md |
| 2026-12-17 | No. 35: "Born Again" by Star Moles (based in Philadelphia via New Hampshire; Dead Oceans; October 2026; written by Emily Moales; photo by Louise Sullivan, per The Line of Best Fit; no badge, 383.1K). First post with Claude's background first and Dan's thoughts after | Sixteenth song | songs.yaml |
| 2026-12-17 | No. 35 copy edited for clarity. Standing rule: background paragraphs explain every name and number for a reader new to the artist | Dan found the syntax hard to follow and context missing | songs.yaml; docs/handoff.md |
