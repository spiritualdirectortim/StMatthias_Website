# Gemini-generated homepage photos

AI-generated with Gemini (Nano Banana Pro, Google AI Pro account), 2026-11-05.
Brief: photorealistic, candid documentary style, people aged 25–35 doing things,
no recognizable church architecture. These are illustrations, not photos of real
parishioners. Replace them with real parish photography when it exists.

- `*.jpg` are the full-size originals (2752×1536 for 16:9, 2400×1792 or 1200×896 for 4:3).
- `web/*.webp` are the site-ready exports (cover-cropped, quality 0.82).
- `contact-sheet.jpg` shows all 30 at a glance.

| Homepage slot (`data-image-slot`) | Web file(s) | Original |
|---|---|---|
| `featured-event-*` for Masses of Remembrance | `hero-masses-of-remembrance-2400/1200.webp` | `hero-remembrance-v3.jpg` |
| `featured-event-*` for Caroling, Cookies & Cocoa | `hero-caroling-cookies-cocoa-2400/1200.webp` | `hero-caroling-v2.jpg` |
| `featured-event-*` for Christmas Eve Masses | `hero-christmas-eve-masses-2400/1200.webp` | `hero-christmas-eve.jpg` |
| `featured-event-fallback` | `hero-weekend-mass-2400/1200.webp` | `hero-fallback-mass.jpg` |
| `support-the-parish` (16:9) | `support-the-parish-800.webp` | `support-the-parish.jpg`: a couple giving an envelope and cash at an offering box (replaced 2026-11-05). The earlier volunteers image is kept as `support-the-parish-volunteers.jpg` and is unused. |
| `mission-worship`, `-faith-formation`, `-service`, `-welcome`, `-community` (4:3) | `mission-*-900.webp` | `mission-*.jpg` |
| `event-<id>` Upcoming cards | `event-<id>-960.webp` (960×540) | `event-<id>.jpg` |
| `event-masses-of-remembrance`, `event-caroling-cookies-cocoa`, `event-christmas-eve-masses` | `event-<id>-960.webp` | cropped from the matching hero |
| `support-<fund>` giving posters (4:3) | `support-<fund>-800.webp` (800×600) | `support-<fund>.jpg` |

Hero images keep the people right of center and darker space on the left for the headline.

## Inner pages (generated and wired in 2026-11-05)

`scripts/build.py` fills the Events-page event photos and the Support Us giving cards. The heroes and section photos are fixed `<img>` tags in each page's HTML; to swap one, replace the file in `web/` with the same name.

People reflect the parish: mostly white, Asian and Filipino, with some Latino families.
`contact-sheet-inner-pages.jpg` shows this set.

| Page slot | Web file | Notes |
|---|---|---|
| `about-hero`, `sacraments-hero`, `faith-formation-hero`, `ministries-hero`, `events-hero`, `support-hero` | `<slot>-960.webp` (960×1200, 4:5) | Subjects centered, so the 16:9 phone crop works too |
| `sacrament-baptism`, `-reconciliation`, `-eucharist`, `-confirmation`, `-marriage`, `-anointing`, `-holy-orders` | `<slot>-1200.webp` (1200×900, 4:3) | |
| `formation-children-families`, `-youth`, `-adults`, `-becoming-catholic` | `<slot>-1200.webp` | |
| `ministry-welcome`, `ministry-service` | `<slot>-1200.webp` | |
| `events-weekend-mass` | `events-weekend-mass-1200.webp` | |
| Events page `event-*` and Support Us page `support-*` | reuse the homepage files above | |

The remaining ministry images—`ministry-worship` (music rehearsal), `ministry-care` (Communion to the homebound), and `ministry-parish-support` (grounds work day)—are now stored in `images/generated/` and used on the Ministries page. All three use the parish's chosen `*-final.webp` images.
Not generated on purpose: the `staff-*` portraits. Those are real photos in `images/staff/`, taken from the current Staff Directory (Timothy Valderrama's is his own).

Generated but not wired in: `about-mission.jpg` / `web/about-mission-1200.webp` (parishioners over coffee under oak trees after Mass), made for the About Us mission section. Unused: the parish chose its own image for that slot, `images/generated/about-church-exterior-welcome-final.webp` (families arriving at the church with the priests greeting them at the door).

## Parishioner likenesses (first cast 2026-11-29, recast 2026-12-06)

Every image in the tables above was regenerated with the same scene, but the people now resemble
real parishioners from `Portraits/`. The site's `web/*.webp` files were replaced in place (same names
and sizes), so no HTML changed. The generic originals above are kept; the new full-size originals are in
`Parishioner-Likeness/<slot>.jpg`, with `Parishioner-Likeness/contact-sheet.jpg` showing all 50.

### What changed on 2026-12-06

The parish replaced most of `Portraits/`. The old directory photos 1000079943–1000079976 were removed,
and new ones were added: 1000080331–1000080391 (including directory couples Allen, Boram, Dwyer, Kaz and
Warnock, and 1000080387, Deacon Rich's directory photo), `DeaconDavidandMildred.jpg`, `DeaconRich.jpg`,
`Taris.jpg` (a child, the same photo as 1000080354), and the parish's own photos of Tim, Shine, Mel, Lisa,
Jeri, Brady, Colton, Fr. Roy and Fr. Al. Every site image was checked against the new folder. The 28 images
that showed someone no longer in `Portraits/` were recast with ChatGPT (GPT-6.2, High effort; the
"6.1 Sol" model the parish asked for is not offered in the account). Each edit kept the scene and only
swapped the people. `support-mass-stipend` was left as it is, at the parish's request.

### How they are cast

- Everyone in focus comes from `Portraits/`. Background crowds are soft and out of focus so no face there is
  recognizable. Babies and small children are not based on anyone; Taris (`Taris.jpg`) is the one child cast.
- No child's face from the blue-background directory photos is used.
- Every portrait is used at least once before anyone repeats, and repeats lean young.
- Couples and people photographed together stay together (directory couples stay couples; family pairs
  stay family). Unrelated people are not paired as spouses. Tim and Shine are always together, trim and athletic.
- Every priest is Fr. Roy Remo or Fr. Alner (Al) Nambatac. Fr. Roy: the left priest at the church doors
  (`images/generated/about-church-exterior-welcome-final.webp`), `sacrament-holy-orders`,
  `support-st-patricks-seminary`. Fr. Al: the right priest at the church doors (with glasses),
  `sacrament-baptism`, `sacrament-anointing`. `sacrament-reconciliation` shows only a stole on a chair.
- Deacons: Deacon Rich Foley greets families at the church doors and stands behind the parents in
  `sacraments-hero`. Deacon David Rolandelli and his wife Mildred asked on 2026-12-07 not to appear in site
  images (see below), so no deacon couple is shown.
- Tim & Shine accuracy pass (2026-12-07): the parish found Tim and Shine too far from their photos. Every image
  with them was redone from `Tim.jpg` and `Shine.jpg` with GPT-6 Pro, keeping each scene. What fixed it: Tim
  has light, fair skin with a warm pink tone (not tanned), a wide, round face with full cheeks, smooth skin with
  only light smile lines, a soft brow, close-cropped dark stubble, and looks about 40; Shine has a soft oval face
  with full, rounded cheeks, long straight dark-brown hair parted slightly off center, and pearl studs. Tim
  needed a second "one change only" pass in three images.
- Melanie Dresbach, the music director, is in every music image: at the piano in
  `images/generated/ministry-worship-final.webp` and leading the carolers in `hero-caroling-v2`.
- Choir rehearsal, `images/generated/ministry-worship-final.webp` (redone 2026-12-07 at the parish's request
  for more singers; full-size original `images/generated/ministry-worship-v6-five-singers.jpg`, previous
  version `ministry-worship-v5-portraits.jpg`): Melanie at the piano and five singers behind it, left to right
  1000080435, Shine, 1000079747, 1000079748 and Sharon McQueen (1000080429, her portrait added back to
  `Portraits/` on 2026-12-07, shown about 15 years younger). All five were named by the parish as the choir.
  The parish then asked for 1000080435 (far left, olive jacket) to look more like her photo. The fix was to
  keep her face full and round rather than slimmed: wide round face, full soft cheeks, small narrow eyes that
  crinkle into crescents, short broad nose, rosy cheeks, smooth forehead, center-parted brown hair close
  along her cheeks. It took two "one change only" passes, because turning her toward her music narrowed her
  face again. After that the parish found her head too big for her body, so it was made about 15% smaller
  with her face kept the same. Her head is now about the size of Shine's, next to her.
- Communion to the homebound, `images/generated/ministry-care-final.webp` (2026-12-06; full-size original
  `images/generated/ministry-care-v5-portraits.jpg`): 1000079758 brings Communion to 1000079757.
- Lisa Bamford, the parish secretary, is behind the desk in `support-mass-stipend`; the couple there is fictional.
- On 2026-11-29 the couples in portraits 1000079949 and 1000079950 withdrew permission; their likenesses are in no site file.
- On 2026-12-07 Deacon David and Mildred Rolandelli (`DeaconDavidandMildred.jpg`, their blue-background
  directory photo) asked not to be in the website images. Their two images were recast with other
  blue-background directory couples: the Dwyers in `mission-worship` and the Kazes in
  `formation-children-families`. The two tiles in `Parishioner-Likeness/contact-sheet.jpg` were replaced
  too. Never cast the Rolandellis again.
- Later on 2026-12-06 the parish asked for six touch-ups: the Allens replaced the young man and his
  mother in `event-mary-mother-of-god`; Taris became the boy in `event-preschool-dine-out-night`; the girl in
  `faith-formation-hero` got her legs back; 1000079925's misaligned eyes were fixed in `formation-youth`;
  1000080358 was made about 20 years younger in `mission-faith-formation`; and an older father replaced the
  young man holding the newborn in `support-annual-appeal`. Then `support-regular-collection` was made from
  scratch to show how the parish really takes up the collection (see below), and 1000080363 was made about
  20 years younger in `support-st-patricks-seminary`.
- The collection at St. Matthias: an usher stands in the aisle and holds a long-handled basket out into the
  pew, and people drop their envelopes in. Parishioners never pass the basket down the pew.
- Homepage heroes are 1672 px wide from ChatGPT, so the 2400 px hero webps are upscaled. Other ChatGPT
  originals are about 1450 px; the Gemini ones are 1200 to 2752 px.

| Slot | Portrait files used | Made with |
|---|---|---|
| `hero-remembrance-v3` | Dwyer, Loren & Evie (1000080388) | ChatGPT, 2026-12-06 |
| `hero-caroling-v2` | 1000079754, 1000079930, Melanie Dresbach (`Mel.jpg`) | Gemini |
| `hero-christmas-eve` | 1000079757; Boram, Dan & Ann (1000080386); 1000080353 at the right edge | ChatGPT, 2026-12-06 |
| `hero-fallback-mass` | 1000079748, 1000079925, Colton (the outdoor portrait), Jeri | Gemini |
| `support-the-parish` | Kaz, Joseph & Kathleen (1000080389) | ChatGPT, 2026-12-06 |
| `mission-worship` | Dwyer, Loren & Evie (1000080388), shown about 15 years younger (replaced the Rolandellis, who withdrew) | ChatGPT, 2026-12-07 |
| `mission-faith-formation` | 1000080362, 1000080358 (shown about 20 years younger, at the parish's request), Taris | ChatGPT, 2026-12-06 |
| `mission-service` | 1000079751, 1000079935, 1000079937 | Gemini |
| `mission-welcome` | 1000079750, 1000080359 (greeter), 1000080357 and 1000080360 (arriving) | ChatGPT, 2026-12-06 |
| `mission-community` | 1000079752, 1000079755, 1000079756 | Gemini |
| `event-welcome-weekend` | 1000079928, 1000079929, 1000079931, 1000079938 | Gemini |
| `event-rosary-for-peace` | 1000080364, 1000080331 (both shown about 20 years younger, at the parish's request) | ChatGPT, 2026-12-06 |
| `event-svdp-winter-drive` | 1000079754 | Gemini |
| `event-preschool-dine-out-night` | 1000080355 (dad), Taris (the boy beside him), 1000080361 (grandpa) | ChatGPT, 2026-12-06 |
| `event-thanksgiving-mass` | 1000079752 (mother and teen son) | ChatGPT, 2026-12-06 |
| `event-immaculate-conception` | 1000080391 (flowers), 1000080334 (pew) | ChatGPT, 2026-12-06 |
| `event-mary-mother-of-god` | Allen, Bob & Lynda (1000080385), as grandparents with the newborn | ChatGPT, 2026-12-06 |
| `event-ash-wednesday` | 1000079930 | Gemini |
| `event-christmas-cards-for-jails` (bulletin announcement) | 1000079753 (the young man and his mother, together), Jeri, 20261207_160538 (shown about 15 years younger); painted in the style of `event-mlk-day-of-service` | ChatGPT (Extra High), 2026-12-15 |
| `support-regular-collection` | 1000080334 (the usher, shown about 20 years younger and slimmer, at the parish's request), Bill and Mary Schorr (1000079965) in the pew, and beside them 1000080364, shown about 20 years younger (he replaced the Schorrs' son Tim on 2026-12-08, at the parish's request, with ChatGPT GPT-6; later that day Bill's and Mary's faces were redone from their directory photo for a closer likeness, shown in their late 50s); a new scene, set in a church modeled on St. Matthias | ChatGPT, GPT-6 Pro (for a more natural, less AI look), 2026-12-06; the usher's big grin was then softened to a slight smile with GPT-6.2 |
| `support-roofing-fund` | the two young men in 1000079755 on the roof; 20261207_160538 holding the ladder (he replaced the mother from 1000079752 on 2026-12-08, at the parish's request) | Gemini; the ladder figure recast with ChatGPT (GPT-6), 2026-12-08, with a second "one change only" pass to turn his face toward the camera and match his round face |
| `support-christmas-collection` (featured card, Support Us, added 2026-12-17) | Edited from the parish's own photo of the St. Matthias sanctuary in Advent (supplied 2026-12-17), turned into Christmas Mass: Fr. Al (`FrAl-150x150.jpg`) at the altar, Deacon Rich Foley (`DeaconRich.jpg`, shown younger and slimmer) beside him, 20261208_122338 as the reader at the ambo (shown about 15 years younger), and at the left front a young choir led by Melanie Dresbach (`Mel.jpg`) with singers 1000079747, 1000079748, 1000080360 and 1000079925, in Christmas clothes | Gemini, Nano Banana 3 (2K, 4:3), 2026-12-17; a second pass moved the choir in front of the wreath, brightened the left side and removed a sanitizer bottle. Original `Parishioner-Likeness/support-christmas-collection.jpg`; the first pass (choir behind the wreath) is kept as `support-christmas-collection-alt-choir-behind-wreath.jpg`. Replaced a same-day usher-and-basket version (1000080361, 1000079927) |
| `support-annual-appeal` | 1000079928 (the father with the newborn; earlier 1000080360, then 1000079931, before the parish chose 1000079928) | ChatGPT, 2026-12-06 |
| `support-building-fund` | 1000079747, 1000079748, 1000079759 | Gemini |
| `support-st-vincent-de-paul` | 1000079751, 1000079925, 1000080334 (at the door) | ChatGPT, 2026-12-06 |
| `support-faith-formation` | 1000079924 | Gemini |
| `support-mass-stipend` | the couple: fictional, not from the parish; behind the desk: Lisa Bamford. Left as is | Gemini |
| `support-flower-offering` | 1000080331, 1000080357 | ChatGPT, 2026-12-06 |
| `support-holy-days` | 1000079930 (daughter and mother) | ChatGPT, 2026-12-06 |
| `support-world-mission-sunday` | 1000079936, Brady (school portrait), Colton | Gemini |
| `support-st-patricks-seminary` | Fr. Roy, 1000079935, 1000080363 (shown about 20 years younger, at the parish's request), 1000079929 | ChatGPT, 2026-12-06 |
| `support-human-development` | 1000079748, 1000079929, 1000079937 | ChatGPT |
| `about-hero` | Tim & Shine Valderrama (`Tim.jpg`, `Shine.jpg`) | ChatGPT; faces redone for accuracy 2026-12-07 (GPT-6 Pro) |
| `sacraments-hero` | Tim & Shine (the parents), Deacon Rich Foley, Jeri | ChatGPT, 2026-12-06; Tim & Shine's faces redone for accuracy 2026-12-07 (GPT-6 Pro, two passes; the frame is now slightly wider) |
| `faith-formation-hero` | 1000080359 (mother; the father was removed; the girl's missing legs were added) | ChatGPT, 2026-12-06 |
| `ministries-hero` | 1000079936, Colton | Gemini |
| `events-hero` | 1000079751, 1000079924, 1000080360 (with the plate), 1000080353, 1000079756 (foreground) | ChatGPT, 2026-12-06 |
| `support-hero` | 1000080355 and Taris (the mother was removed) | ChatGPT, 2026-12-06 |
| `sacrament-baptism` | Jeri, Fr. Al, Mary Schorr and her son Tim (1000079965) | ChatGPT, 2026-12-06 |
| `sacrament-reconciliation` | 1000079928 | ChatGPT |
| `sacrament-eucharist` | Boram, Dan & Ann (1000080386), as grandparents | ChatGPT, 2026-12-06 |
| `sacrament-confirmation` | Brady (school portrait) with his father Colton | Gemini |
| `sacrament-marriage` | Tim & Shine Valderrama | ChatGPT; faces redone for accuracy 2026-12-07 (GPT-6 Pro, two passes; the frame is now a little tighter on the couple) |
| `sacrament-anointing` | 1000079929 (beside the bed), Fr. Al; the patient is a fictional young Black woman in her late 20s, not from `Portraits/` (on 2026-12-08 the parish asked for her in place of 1000079939) | ChatGPT, 2026-12-06; patient replaced with ChatGPT (GPT-6), 2026-12-08 |
| `sacrament-holy-orders` | Fr. Roy (`FrRoy-headshot-1-150x150.jpg`) shaking Tim's hand, with Shine beside Tim, outside St. Matthias after Mass (`sacrament-holy-orders.png`) | ChatGPT, GPT-6 Pro, 2026-12-07. Made from scratch at the parish's request after head-size edits went too far each way. The church behind them is the real St. Matthias exterior, from `images/references/st-matthias-street-view.jpg` (the earlier version showed an invented gothic stone church) |
| `events-weekend-mass` | 1000079754, 1000079758, 1000079925, 1000079927, 1000079939 | ChatGPT |
| `formation-children-families` | 1000079747, 1000079759, 1000079938, Kaz, Joseph & Kathleen (1000080389) reading the picture book, shown about 15 years younger | ChatGPT, 2026-12-06; later that day 1000079747's eyes were fixed and 1000079938 got her missing leg back (GPT-6 Pro); on 2026-12-07 the Kazes replaced the Rolandellis, who withdrew (GPT-6.2, High) |
| `formation-youth` | 1000079747, 1000079755, 1000079925, 1000079935, Brady | ChatGPT; 1000079925's eyes fixed 2026-12-06 |
| `formation-adults` | 1000079926; second from left, a parishioner from a photo the parish supplied on 2026-12-08 (blonde, patterned fleece; not yet in `Portraits/`), shown about 15 years younger, in place of 1000079932; Warnock, Pat & Liz (1000080390), 1000080362, 1000080391 | ChatGPT, 2026-12-06; second-from-left woman replaced with ChatGPT (GPT-6), 2026-12-08 |
| `formation-becoming-catholic` | 1000079937, Jeri | ChatGPT |
| `ministry-welcome` | 1000079748, 1000079927 (greeter), Allen, Bob & Lynda (1000080385) | ChatGPT, 2026-12-06 |
| `ministry-service` | 1000079751, 1000079930 | ChatGPT |
| `images/generated/ministry-worship-final.webp` | Melanie Dresbach (piano); singers 1000080435, Shine, 1000079747, 1000079748, Sharon McQueen (1000080429) | ChatGPT GPT-6 Extra High, 2026-12-07 (five singers at the parish's request; original `images/generated/ministry-worship-v6-five-singers.jpg`) |
| `images/generated/ministry-care-final.webp` | 1000079758, 1000079757 | ChatGPT, 2026-12-06 |
| `images/generated/ministry-parish-support-final.webp` | 1000079747, 1000079935, 1000079925, the pair in 1000079754 | Gemini |
| `images/generated/about-church-exterior-welcome-final.webp` | Deacon Rich Foley, Fr. Roy, Fr. Al at the doors; the arriving families are small, distant figures, mostly seen from behind | Gemini |

### Added 2026-12-06 (late): photos for the events that showed drawings

The redesigned homepage and Events page drew a line-art icon for any event without a photo. The parish does not
want icons standing in for photos, so these eleven were generated from scratch (portrait references plus, for
scenes inside St. Matthias, `images/church-interior.jpg`). `scripts/build.py` no longer draws anything in a photo
slot; an event with no photo borrows the weekend Mass photo and is named when the build finishes.

Made with ChatGPT (Latest, effort High). The parish asked for "Gemini Nova or ChatGPT 6.1 Sol"; neither is offered
in its accounts, so Gemini 4 Neon and ChatGPT Latest were given the same prompt. ChatGPT kept the likenesses, made
the couple younger and slimmer as asked and blurred the bystanders; Gemini drew the church more faithfully but
ignored the younger/slimmer request and left invented strangers sharp.

Rules for this set: nobody appears twice in it; seniors are shown about 15 years younger and heavier people
slimmer, still recognizable; nobody else is in focus.

| Slot | Portraits used | Scene |
|---|---|---|
| `event-advent-evening-of-reflection` | 1000079750, 1000079932 | praying and reading in a pew, Advent candle in front |
| `event-taize-sung-rosary` | Melanie Dresbach, 1000080363, 1000079924 | rosary by candlelight |
| `event-leave-the-light-on` | 1000079926 | waiting in a pew outside the reconciliation room |
| `event-ocia-rite-of-acceptance` | 1000080357 (candidate), 1000080358 (sponsor; second pass made him younger) | signing the forehead with the cross |
| `event-reconciliation-fr-al` | Fr. Al, 1000079936 (seen from behind) | face-to-face confession |
| `event-christmas-day-mass` | Warnock, Pat & Liz (1000080390) | sharing a hymnal by the crèche |
| `event-holy-family` | Kaz, Joseph & Kathleen (1000080389) | at the nativity in the church |
| `event-epiphany` | 1000079756, 1000079759 (not a couple) | setting the Magi into the nativity |
| `event-simbang-gabi-st-charles` | 1000079757, 1000079758 (not a couple) | carrying lit parols to church at dusk |
| `event-simbang-gabi-st-matthias` | Fr. Roy, 1000080359, 1000080355 (not a couple) | bibingka and salabat at the reception |
| `events-advent-christmas-hero` (4:3, Events page header) | Dwyer, Loren & Evie (1000080388) | lighting the second Advent candle; a second pass swapped a snuffer for a taper |
| `events-advent-christmas-hero-week3` (from the Third Sunday of Advent) | Warnock, Pat & Liz (1000080390), shown about 15 years younger | lighting the pink candle; ChatGPT, 2026-12-10 |
| `events-advent-christmas-hero-week4` (from the Fourth Sunday of Advent) | Tim & Shine Valderrama | Shine lights the last purple candle; ChatGPT, 2026-12-10 |
| `events-advent-christmas-hero-christmas` (from 4 p.m. Christmas Eve) | Allen, Bob & Lynda (1000080385), shown about 15 years younger | lighting the white Christ candle; ChatGPT, 2026-12-10 |

Web files: `web/event-<id>-960.webp` (960×540) and `web/events-advent-christmas-hero[-week3|-week4|-christmas]-1200.webp` (1200×900). The Events page swaps the header photo on each Sunday so the candles match the wreath.
Originals: `Parishioner-Likeness/<slot>.jpg` (1672×941, or 1448×1086 for the header).

