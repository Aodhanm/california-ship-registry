# Citation audit, 2026-12-16: neighbour mix-ups

Trigger: a reader's reference review (2026-12-15) flagged 90 calendar citations whose cited document's date did not match the visit, while the neighbouring document's date did.

## Test
For every `ca-record` citation (1,872), compare the visit's own excerpt with the cited document's calendar summary in the C-A catalogue. When the excerpt is verbatim the summary of a *different* document in the same volume, and no citation in the visit names that document, the visit was built from that document and cites the wrong one.
- 1,376 citations: the cited document is the excerpt's source.
- 129: the excerpt's document is already cited elsewhere in the same visit (legitimate secondary citations).
- 99: the excerpt belongs to an uncited document. 74 are neighbours (within 3 IDs), 22 are stale IDs from an earlier numbering (e.g. ca14 d1007 = d214), and 3 are far apart.

## Corrected (data/visits.csv)
90 citations in 90 visits: `doc`, `scan` and the `url` page set to the excerpt's document. Each carries the note "doc id corrected 2026-12-16 (was dN)". Every visit's date agrees with the new document's catalogue date, exactly or to the year where the catalogue date is blank. Written through harness_safety.safe_write with a CSV validator; guards HARD 0.

## Cause
The leaf check in `check.py` (citation-drift, 2026-10-08) cannot see this class: two calendar documents often share one leaf, so a citation to the neighbour lands on the right page and passes.

## Prevention
`check.py` now runs an **excerpt-doc** check (WARN), which flags any visit whose excerpt is the summary of a document no citation names. It gives 84 warnings on the pre-fix data and 4 after.

## Open (manual)
- 4 visits with two or more mispointed citations (v0725, v0738, v0744, v1443): fixing them automatically would collapse distinct citations onto one document.
- 22 citations whose doc id is not in the catalogue and whose excerpt is not found. Most are ca54 old-numbering IDs; the leaf still links correctly.
- From the reader's queue: 3 adjacent-date rows whose excerpt was rewritten (v0042 *San Carlos*, v1041 *Lydia*, v1790), 4 disjoint-scan rows and 6 rows with no calendar pair. These need the leaves read.

## 2026-12-21: the open items, plus what two new guards found

### Corrected
- **20 dead or missing document ids resolved:** 13 old-numbering ids in C-A 54 and C-A 14 (for example ca54 d2012 → d110, ca14 d1012 → d218), ca12 d324b → d325, ca39 d231 → d86 (×2), ca39 d237 → d93 (with its leaf), ca40 "d—" → d94 (×2), and two free-text references (v0231 → ca54-d279, v2258 → ca54-d183). In every case the cited leaf and the catalogue summary match exactly one current document. Two free-text references that cover several documents (v2259, v2260) were left as written.
- **Neighbour and leaf errors from the reader's queue:**
  - v1790 → ca41-d65; v1770 → ca41-d49 (both excerpts are leaf-verified catalogue summaries).
  - v1461 → ca41-d13 (lists the Triton).
  - v0042 → ca1-d103, which names the San Carlos as well as the Príncipe. The 2026-10-08 change to d102 had picked a different document.
  - Leaf fixes: v0081 (n67 → n68), v0616 (ca10-d8, n5 → n4).
  - v1041 needs no change: both candidate documents concern the Lydia.
- **Multi-citation visits:**
  - v0725 → d248; v0738 → d356; v0744 → d351; v1443 → ca27-d163.
  - The exact duplicates left in v0738 and v0744 were removed.
- **Found by the new guards (see Prevention):**
  - v0282 → ca6-d224; v0355 → ca24-d53.
  - Collapsed pairs restored to distinct documents: v0642 → ca14-d370, v0779 → ca11-d485, v0961 → ca12-d429.
  - v0735: the cite moved from d315 (a mission founding) to d316 (the Alexander).
  - v0257 → ca14-d180; v0037 → ca1-d80.
  - 10 exact duplicate citations removed.
- **Misidentified vessels (each leaf read, 2026-12-21):**
  - v2144 "Carmen" → **Karimoko**. The C-A 40 n81 customs list reads "Bergⁿ Amⁿ Carimaer … 14". Bancroft, HoC III, lists the "Karimoko (or Carimacu), Hawaiian brig … paying $14 and $314". The flag disagreement (the copy says American) is recorded in `sources_disagree`.
  - v2140 "Amiga" → **Tenieya**, on the same list, as Bancroft's vessels of 1827 also give it.
  - v1372 "Apollo" → **Kreyser**. C-A 46 n230: "salida de la Frgta. de Grra. 'Creiser', pª Sⁿ Petersburgo".
  - v2161 "María" → **Marta**. C-A 31 n210: "fragata ballenera de los Estados Unidos 'Marta,' su captⁿ David K Drabe". The excerpt had also misread "Espadon … Batau" as "Española (Capt. Baker)".
- **Ship pages:** the per-vessel pages had not been rebuilt since 2026-09-22, so neither the 2026-10-08 nor the 2026-12-16 corrections had reached them. 383 pages whose address is unchanged were regenerated. amiga.html was removed and tenieya.html and marta.html added.

### Held for a ruling (not changed)
- **v0614 "Eliza", 1798.** Its only leaf (C-A 10 n17) is about the "Loter", Captain "Dovr" (the Otter, Ebenezer Dorr), and never names an Eliza. The record is the Otter under the wrong name, and as a 1798 letter about a 1796 visit it may be a retrospective mention.
- **v1410 "Asia" and v1411 "Constante", 24 Nov 1825.** The cited leaf (C-A 46 n360) names no vessel. Its "Los del escuadrón tendrán igual sueldo" refers to a cavalry squadron, not the naval squadron. These look like phantoms. The real Asia and Constante surrender at Monterey, April–May 1825, is documented at C-A 46 d74, d77, d162, d220 and d300.
- **For review:**
  - "Bounded fill" visits pinned to a single document that does not match: v0111, v0112, v0114 (ca5-d203); v0276, v0277 (ca6-d231).
  - Unconfirmed: v0610 (Eliza), v0609, v1288 (Loriot), v1500 (Franklin).
- **The 2026-10-08 re-alignment pool:** 155 citations still carry "UNVERIFIED alignment". 118 are on unnamed-vessel visits, which a name screen cannot check.

### Prevention (scripts/check.py)
- `excerpt-doc` now drops the catalogue's "✓ VERIFIED vs scan …:" prefix before comparing. That prefix is why it missed v1790 and v1770.
- New `duplicate-cite` WARN: a visit that cites the same document and leaf twice. On 2026-10-08 two different stale ids were sometimes "aligned" onto one document, and the leaf check passed both.
- Current output: HARD 0; excerpt-doc 0; duplicate-cite 1 (v0614, held); stale doc id 2 (v2259, v2260).

### A defect found, not fixed
On 2026-10-08 a flag-review note was written into `name_variants` for 10 vessels, for example "CaAuIFrorniA (7) [flag blanked 2026-10-08: …]". `build_ship_pages.py` turns that text into page titles and addresses, so a full rebuild would rename 10 pages. Those pages were left at their 2026-09-22 version until the note is moved to its own field.

### 2026-12-21, later: the held items ruled
- v0614 → the *Otter*, as a `mention` (Class 7). v1410 and v1411 → `data/dropped-visits.csv` (phantoms). Details in `FALSE-POSITIVE-REGISTER.md`, sweep log 2026-12-21.
- The 10-08 flag notes were moved out of `name_variants` into the false-positive register, and two " | " separators became "; ".
- All ship pages were rebuilt in one pass: 399 vessel pages, plus the register and sitemap. New: columhiw-garble.html. Removed as stale: consecuencia.html (dropped on 2026-10-08), and nuestra-senora-del-carmen.html and nuestra-senora-del-rosario.html (each vessel now has a single page).
- Guards: HARD 0; excerpt-doc 0; duplicate-cite 0; stale doc id 2 (v2259, v2260, multi-document free-text references).
