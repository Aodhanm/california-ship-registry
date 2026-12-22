# The 155 "UNVERIFIED alignment" citations, 2026-12-21

On 2026-10-08, 163 citations were re-pinned to their cited leaf without checking that the document named the vessel. Each was noted "neither candidate names the vessel, so the leaf is trusted - UNVERIFIED alignment". After the fixes of 2026-12-21, 155 remained. Every one has now been checked against the C-A catalogue, and the leaf was read where the catalogue could not settle it.

## Result
- **142 verified.** For 113 the visit's excerpt is the cited document's own summary. For 10 the document names the ship on the same date. 19 were confirmed on content: the excerpt glosses the document in English, or the visit is a bounded cluster and the cited document belongs to it. Each note now reads "verified 2026-12-21 against the catalogue: …".
- **7 corrected to the right document on the same leaf:**
  - v1291 → ca46-d97 (the Almira, Capt. Doggett);
  - v1554 → ca47-d1237 (the Karaymakú);
  - v1436 → ca47-d221 (the San Pedro ship register);
  - v0277 → ca6-d255 (the Princesa's storm damage);
  - v0609 → ca10-d72 (the Concepción's smallpox);
  - v1500 → ca47-d705 (the Franklin's pase, 14 Nov 1827), with the visit re-dated from it;
  - v1288 → ca46-d242.
- **2 vessels re-identified from the leaf:**
  - v1288 "Loriot" (1823) is the **Thomas Nowlan**. C-A 46 n190 reads "la Fragata Inglesa nombrada «Tomás Nowlan» y Bergⁿ «Jⁿ Begg»". The Loriot's record now begins in 1833.
  - v0610 "Eliza" (1798) is the **Gallant**. C-A 10 n199 has "los 4 marinᵒˢ Americanos del bergantín «El Galan»", and Bancroft HoC I has "the American vessel Gallant". I believe the harvest merged Bancroft's next sentence, which concerns the Eliza in May 1799 (my inference). The unrelated second citation (the Princesa's voyage) was removed.
- **2 dates corrected:** v1606 and v1608, 1829 → 1828. Leaf C-A 47 n405 is headed "1828 - Sⁿ Diego".
- **1 dropped:** v1407. Neither its excerpt (the Echeandía transition) nor its document names a vessel (Class 1, no hull).
- **1 still flagged:** v0276 "Loretana" (1793). No 1793 document in C-A 6 names the Loretana; C-A 6 d314 names her only in 1794.

## Also fixed
- **90 citations had no link to their leaf.** The links were built from the catalogue's item and the cited leaf. A new `missing-link` WARN in `check.py` will catch any that come back.
- 12 links open a later page of the cited document than the first one; that is deliberate, so they were left.

## Noted, not changed
- **Spelling twins in the vessel list:** `thomas nowlan`, `tomas nowlan` and `nowlan` are, I believe, one ship. They need a Class-5 merge.
- **The Loriot's blank flag:** it was blanked on 2026-10-08 because its records disagreed (britain ×1, usa ×5). The British record was v1288, now moved to the Thomas Nowlan, so the remaining records agree. Refilling the flag waits on CODEBOOK defining `flag`.
