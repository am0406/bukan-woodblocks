# Tracking reused woodblocks in *bukan*

*Bukan* (武鑑) were directories of samurai lords and officials, reprinted for about 200 years in Edo Japan. Publishers often printed new editions from old woodblocks. I wanted to find groups of books printed from the same blocks over a long period, as a first step towards asking whether block damage could help put undated books in order.

**Result: I needed 8 families of books and found 1, plus 1 probable. Alas, maybe someone can go futher than I could.**

## What I was looking for

A family is 4 or more firmly dated books that share 30 or more blocks, span 10 or more years, and share no blocks with another family. I lowkey considered approaches like training a neural net on lots of blocks, but each artist was diff, and ultimately there wasn't enough data for that.

| | Family 1 | Family 2 |
|---|---|---|
| Status | Confirmed | Probable |
| Titles | 文化武鑑 | 弘化武鑑, 嘉永武鑑, 安政武鑑 |
| Publisher | 須原屋 (Suharaya), Edo | 須原屋 (Suharaya), Edo |
| Dates | 1806–1816 (10 years) | 1847–1858 (11 years) |
| Books | 10 | 5 |
| Pages shared by 4+ books | 58 of 76 sampled | 34 of 76 sampled |
| Blocks shared by 4+ books | 31 | 18 |

One block normally printed a sheet that was folded into two pages, so I count sheets, not pages, as blocks. Both block counts come from 5 books per family. Family 2 is only probable because I confirmed 18 blocks, not 30.

**Book IDs**

- Family 1: 200018842 (1806), 200018847 (1807), 200018859 (1809), 200018861 (1810), 200018864 (1811), 200018866 (1812), 200018869 (1813), 200018871 (1814), 200018872 (1815), 200018873 (1816)
- Family 2: 200018966 (1847), 200018981 (1850), 200019340 (1855), 200019345 (1856), 200019348 (1858)

## What I found

- In the large-format books, the pages I sampled fall into 13 chains of books sharing blocks. Most chains end within 10 years, when all the sampled pages were carved again. Only two chains reach 10 years.
- In the small-format books (袖玉武鑑 and 袖珍武鑑), no sampled block lasted more than 4 years.
- Recut pages can look almost identical to the originals: same text, same layout, slightly different strokes.

## How it works

1. Sample page images from each book (104 books in all).
2. Find pages with the same content by matching image features.
3. Align each pair, allowing only smooth paper distortion.
4. Measure how well the fine lines agree. If the leftover misalignment is 1.8 px or less (about 0.17 mm) and line agreement is at least 0.62, I call it the same block. Otherwise I treat it as recut or unclear.
5. Link matching pages into blocks, and books into chains.

I set the threshold on a 5-book pilot and did not change it afterwards. In that pilot, 892 of 919 matched page pairs passed as the same block. The threshold rejects simulated recuts with 0.2 mm deviations, but 0.15 mm ones would pass.

Large-format scans show two facing pages, so I split them at the binding before matching. Small-format scans show one page each and did not need this.

## Limits

- **Matches not checked by hand.** I made 40 overlays to check by eye and have not checked them. Every match here is provisional.
- **Mostly early pages.** I sampled the early part of the large-format books, and one or two short sections of the small ones. Blocks in later sections may have lasted longer.
- **One publisher.** All 104 books are from Suharaya. Other publishers may have treated their blocks differently.
- **Wear never measured.** I did not count gaps or cracks. Nothing here shows whether blocks wear in a way that could date a book.
- **Dates come from the catalogue.** I skipped books whose dates are bracketed there, but did not check the others.

## Files

| Path | Contents |
|---|---|
| `THRESHOLD.json` | The fixed threshold and how it was chosen |
| `results/families.csv` | The two families |
| `results/chains.csv` | All 13 large-format chains, from the first round of sampling (12–20 pages per book) |
| `results/books.csv` | Every book used: ID, title, publisher, date, frames |
| `results/pages_*.csv` | Page-by-page scores. IDs are `book_frame`; `a` is the right page, `b` the left |
| `src/` | Code |

The images are not included. `src/fetch.sh` downloads single pages from CODH one at a time, with a 2-second pause between requests. The scripts store them in `sample/`, which git ignores.

## Credit

Images and catalogue data: 「武鑑全集」 by the [ROIS-DS Center for Open Data in the Humanities (CODH)](https://codh.rois.ac.jp/), adapted from the 「日本古典籍データセット」 (Dataset of Pre-Modern Japanese Text) held by the National Institute of Japanese Literature (NIJL), under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The tables in `results/` are derived from that data and are shared under the same licence.
