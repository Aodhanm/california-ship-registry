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
