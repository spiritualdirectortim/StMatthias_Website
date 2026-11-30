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

## Parishioner likenesses (regenerated 2026-11-29)

Every image in the tables above was regenerated with the same scene, but the people now resemble
real parishioners from `Portraits/`. The site's `web/*.webp` files were replaced in place (same names
and sizes), so no HTML changed. The generic originals above are kept; the new full-size originals are in
`Parishioner-Likeness/<slot>.jpg`, with `Parishioner-Likeness/contact-sheet.jpg` showing all 50.

How they were cast:
- Every adult portrait is used at least once. Younger adults and teens appear about three times each, seniors once.
- Couples and people photographed together appear together (directory couples stay couples; the casual pair photos stay pairs).
- No child's face from the blue-background directory photos was used; children in scenes are not based on anyone.
- The patient in Anointing of the Sick, the person at the door in St. Vincent de Paul, and background crowds are not based on portraits.
- Every priest is Fr. Roy Remo or Fr. Alner (Al) Nambatac, from `images/staff/` (recast 2026-11-29; the parish asked that no other priests appear). Fr. Roy: the left priest at the church doors (`images/generated/about-church-exterior-welcome-final.webp`, full-size original `about-church-exterior-welcome-v4.jpg`), `sacrament-holy-orders`, `support-st-patricks-seminary`. Fr. Al: the right priest at the church doors (with glasses), `sacrament-baptism`, `sacrament-anointing`. No other site image shows a priest; `sacrament-reconciliation` shows only a stole on a chair.
- Deacons (2026-11-29): Deacon Rich Foley (from `images/staff/staff-deacon-rich-foley.jpg`) greets families with Fr. Roy and Fr. Al at the church doors (full-size original `images/generated/about-church-exterior-welcome-v5.jpg`) and stands behind the parents in `sacraments-hero`. Deacon David Rolandelli is not used yet: his photo was not saved to disk.
- Melanie Dresbach, the music director, is in every music image (2026-11-29): at the piano in `images/generated/ministry-worship-final.webp` and leading the carolers in `hero-caroling-v2`, which also feeds the Events-page caroling card. Her likeness comes from her directory photo (short copper-brown hair), not the older staff headshot.
- Choir rehearsal, `ministry-worship` (redone 2026-11-29 at the parish's request; full-size original `images/generated/ministry-worship-v4-choir.jpg`, Gemini, 2400 px): Melanie Dresbach (`Portraits/Mel.jpg`) at the piano, and exactly three singers. Left to right they are Shine Valderrama (`Portraits/Shine.jpg`), 1000079748 (the bearded man in the gingham shirt), and Sharon McQueen (1000079957). The parish said there is no Black man in the choir, so the fourth singer of `ministry-worship-v3-melanie.jpg` was removed.
- Grounds work day, `ministry-parish-support` (redone 2026-11-29 with younger parishioners; full-size original `images/generated/ministry-parish-support-v3-portraits.jpg`, Gemini, 2400 px, from the scene in `ministry-parish-support-v2.png`): left to right, 1000079747 (young woman, kneeling with a plant), 1000079935 (teen boy, behind her), 1000079925 (teen girl, plaid shirt), and the pair from 1000079754 kept together: the young man with the potted plant and the woman in the coral cardigan painting the planter, the one middle-aged adult.
- Lisa Bamford, the parish secretary, is in `support-mass-stipend` (2026-11-29): seated behind the parish office desk, receiving the couple's Mass intention, since Mass requests are her job. Her likeness comes from her staff headshot (`Portraits/Lisa-bamford-headshot-2-150x150.jpg`, the same photo as `images/staff/staff-lisa-bamford.jpg`). The couple was left unchanged.
- On 2026-11-29 the couples in portraits 1000079949 and 1000079950 withdrew permission. Their portraits were removed from `Portraits/`, and the three images they were in (`mission-faith-formation`, `faith-formation-hero`, `support-mass-stipend`) were remade from the generic originals: the first two with other directory couples, and `support-mass-stipend` with a fictional couple who are not from the parish. Their likenesses are no longer in any site file or in `Parishioner-Likeness/`.
- Morgen Smith (1000079966) appears only beside his wife Mary. Her likeness was redone on 2026-11-29 from close, adults-only crops of her directory photo, because the first pass did not look enough like her.
- Made with Gemini (Nano Banana Pro). Gemini hit its daily limit after 37, so the rest were made with ChatGPT (marked below).
  Homepage heroes and `hero-remembrance-v3` are full size (2752 px); the other Gemini images are 1376 or 1200 px, ChatGPT ones 1452 px.

| Slot | Portrait files used | Made with |
|---|---|---|
| `hero-remembrance-v3` | 1000079946 | Gemini |
| `hero-caroling-v2` | 1000079754, 1000079930, Melanie Dresbach (added 2026-11-29, full size 2752 px) | Gemini |
| `hero-christmas-eve` | 1000079757, 1000079966 (Mary Smith's likeness redone 2026-11-29, full size 2752 px) | Gemini |
| `hero-fallback-mass` | 1000079748, 1000079925, the outdoor portrait, the blonde head-and-shoulders portrait | Gemini |
| `support-the-parish` | 1000079967 | Gemini |
| `mission-worship` | 1000079944 | Gemini |
| `mission-faith-formation` | 1000079975 (recast 2026-11-29, full size 2400 px) | Gemini |
| `mission-service` | 1000079751, 1000079935, 1000079937 | Gemini |
| `mission-welcome` | 1000079750, 1000079976 | Gemini |
| `mission-community` | 1000079752, 1000079755, 1000079756 | Gemini |
| `event-welcome-weekend` | 1000079928, 1000079929, 1000079931, 1000079938 | Gemini |
| `event-rosary-for-peace` | 1000079951 | Gemini |
| `event-svdp-winter-drive` | 1000079754 | Gemini |
| `event-preschool-dine-out-night` | 1000079959 | Gemini |
| `event-thanksgiving-mass` | 1000079943 | Gemini |
| `event-immaculate-conception` | 1000079945 | Gemini |
| `event-mary-mother-of-god` | 1000079961 | Gemini |
| `event-ash-wednesday` | 1000079930 | Gemini |
| `support-regular-collection` | 1000079965 | Gemini |
| `support-roofing-fund` | 1000079752, 1000079755 | Gemini |
| `support-annual-appeal` | 1000079975 | Gemini |
| `support-building-fund` | 1000079747, 1000079748, 1000079759 | Gemini |
| `support-st-vincent-de-paul` | 1000079751, 1000079925 | Gemini |
| `support-faith-formation` | 1000079924 | Gemini |
| `support-mass-stipend` | the couple: none, a fictional older Latino couple deliberately unlike anyone in `Portraits/`; behind the desk: Lisa Bamford, the parish secretary, from `Lisa-bamford-headshot-2-150x150.jpg` (added 2026-11-29, full size 2400 px) | Gemini |
| `support-flower-offering` | 1000079954 | Gemini |
| `support-holy-days` | 1000079953 | Gemini |
| `support-world-mission-sunday` | 1000079936, the school portrait, the outdoor portrait | Gemini |
| `support-st-patricks-seminary` | 1000079934, 1000079935 | Gemini |
| `support-human-development` | 1000079748, 1000079929, 1000079937 | ChatGPT |
| `about-hero` | 1000079968: Tim & Shine Valderrama (top couple of 1000079968, plus their own photos), always together, trim and athletic; remade 2026-11-29 with ChatGPT GPT-5.6 Sol, High effort (1086 px) | ChatGPT |
| `sacraments-hero` | 1000079966 (Mary Smith's likeness redone 2026-11-29, full size 1792 px), the blonde head-and-shoulders portrait, Deacon Rich Foley (staff photo) as the deacon behind them | Gemini |
| `faith-formation-hero` | 1000079966 (recast and Mary Smith's likeness redone 2026-11-29, full size 1792 px) | Gemini |
| `ministries-hero` | 1000079936, the outdoor portrait | Gemini |
| `events-hero` | 1000079751, 1000079924, 1000079934, 1000079956 | Gemini |
| `support-hero` | 1000079976 | Gemini |
| `sacrament-baptism` | 1000079961, the blonde head-and-shoulders portrait | Gemini |
| `sacrament-reconciliation` | 1000079928 | ChatGPT |
| `sacrament-eucharist` | 1000079975 | ChatGPT |
| `sacrament-confirmation` | the school portrait (Brady) with his father, the outdoor portrait, about a head taller (2026-11-29, Gemini, full size 2400 px) | ChatGPT, then Gemini |
| `sacrament-marriage` | 1000079968: Tim & Shine Valderrama (top couple of 1000079968, plus their own photos), always together, trim and athletic; remade 2026-11-29 with ChatGPT GPT-5.6 Sol, High effort (1448 px) | ChatGPT |
| `sacrament-anointing` | 1000079929 | ChatGPT |
| `sacrament-holy-orders` | Tim & Shine Valderrama (top couple of 1000079968), from their own photos `Portraits/Tim.jpg` and `Portraits/Shine.jpg`, faces turned toward the camera, trim and athletic; Fr. Roy kept from his staff photo. Replaced later on 2026-11-29 by the parish's own pick, `Parishioner-Likeness/sacrament-holy-orders.png` (1448 px): Tim and Shine shaking hands with Fr. Roy, in a clerical suit, outside the church doors. That PNG is now the full-size original; the earlier `.jpg` is gone | ChatGPT |
| `events-weekend-mass` | 1000079754, 1000079758, 1000079925, 1000079927, 1000079939; same people, moved on 2026-11-29 into the real St. Matthias interior (curved wooden pews, cream walls, tall stained glass, bronze Stations), using `images/church-interior.jpg` as the reference, then redone so every pew in the background faces the front (1447 px) | ChatGPT |
| `formation-children-families` | 1000079747, 1000079759, 1000079938, 1000079959 | ChatGPT |
| `formation-youth` | 1000079747, 1000079755, 1000079925, 1000079935, the school portrait | ChatGPT |
| `formation-adults` | 1000079926, 1000079932, 1000079957, 1000079960, 1000079968 | ChatGPT |
| `formation-becoming-catholic` | 1000079937, the blonde head-and-shoulders portrait | ChatGPT |
| `ministry-welcome` | 1000079748, 1000079947, 1000079955 | ChatGPT |
| `ministry-service` | 1000079751, 1000079930 | ChatGPT |
