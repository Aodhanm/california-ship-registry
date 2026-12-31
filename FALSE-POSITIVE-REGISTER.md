# False-positive register, known fake-ship classes

*The catalog of ways a non-ship (or duplicate) gets minted as a vessel, each with how it's detected and where the guard lives. **Run through this whenever new records/sources are added**, a new volume or book re-triggers every class. Discovered 2026-07-14/15. Companion to REVIEW-QUEUE.md (open items) and the C-A calendar's `ca-data-issue-register.md`.*

## How the guards are wired
- `scripts/harvest.py`, `NONSHIP_RECORDS` (drop specific (ca_vol, doc) records), `STOP_NAMES` (never-a-ship tokens), `ALIAS` (merge spelling twins).
- `scripts/merge.py`, `SHIP_FLAGS` (authoritative national identity), `adjudicate()` (era-splits one name into real ships), `SHIP_FLAGS` overrides stray record flag-hints.
- `scripts/hoc_sweep.py`, `HOMONYMS` (common English words needing maritime context), `NEWSTOP`.
- `scripts/mexperiod_sweep.py`, `strict_clean()` garble gate + fuzzy-attach to established ships.
- `scripts/check.py`, build guards (flag vocab, citations, dates, dedup) block a bad build.

---

## Class 1, the policy/decree phantom
A record about a *law or order concerning ships* becomes a "ship visit."
- **Example:** the 1794 general foreign-exclusion order (C-A 7 d284) → a fake "American *Descubierta*" in 1794. The words "Descubierta" + "American/Boston" in the exclusion text fooled the matcher.
- **Tell:** excerpt is a general order/decree/regulation, no specific arriving vessel; often flagged with a nationality that contradicts the ship name.
- **Guard:** `NONSHIP_RECORDS` in harvest.py. **When adding records: any "orden/bando/reglamento sobre buques extranjeros" is a policy, not a visit.**

## Class 2, one name, several real ships (era-conflation)
Spanish scribes reused/translated names; distinct vessels collapse into one cluster.
- **Examples:** two *Junos* (1767 Cádiz transport ≠ 1806 RAC ship); *Descubierta* = Vancouver's *Discovery* (British, 1792–95) + a Russian imperial corvette (1819–21) + Malaspina's corvette (1791, Spanish); *Catalina* (Lima trader 1813 ≠ later Mexican *Catalina*).
- **Tell:** a cluster spanning decades and/or flags that don't cohere.
- **Guard:** `adjudicate()` in merge.py, split by year. **When adding: check any multi-decade or multi-flag cluster before trusting it.**

## Class 3, the person-as-ship
A captain, supercargo, or owner named where a ship is expected.
- **Examples:** "William Shaler" (master of the *Lelia Byrd*, ca12-d73) → merged to *lelia byrd*; "Kendrick," "Sarrasoff" (=Boris Tarasov the patrón); "Lázaro," "Thomas Marshall," "Juan José" from crime/fine records.
- **Tell:** the name is a personal name; the record is about a person's act (murder, fine, appointment), not an arrival.
- **Guard:** `NONSHIP_RECORDS` (record-specific) or `STOP_NAMES` (if never a ship). **When adding: a two-word Anglo/Hispanic personal-name shape with only 1 visit and a person-context excerpt is suspect.**

## Class 4, the place/demonym-as-ship
A port, region, river, or demonym in italics/quotes.
- **Examples:** "Californio" from a *padrón* (demonym), but the real *Californio* goleta (ca14-d16) is kept; "Sto Domingo" from a salary decree; "Río Pájaro" (a river); "Sonora"/"Catalina" the province/island (handled as HoC homonyms).
- **Tell:** the token is also a place/people name; excerpt is about population, funds, geography.
- **Guard:** `NONSHIP_RECORDS` for the bad record (keep the name if it IS a ship elsewhere); `HOMONYMS` in hoc_sweep.py. **When adding: same name can be both, drop the record, not the name.**

## Class 5, OCR-garble duplicates
The same real ship OCR'd two ways → a fake second ship.
- **Examples:** "Pilrjrim"=Pilgrim, "Wilminfjton"=Wilmington, "Pocahontaa"=Pocahontas, "Leanidas"=Leonidas, "Buitre"/"Vulture" (translation twin), "El otro Boston"/"Otter" (the Spanish pun).
- **Tell:** implausible letter patterns (fj, rj, tk, triple letters, low vowel ratio); or a clean name that's a spelling variant of an existing ship.
- **Guard:** `strict_clean()` gate + fuzzy-attach in mexperiod_sweep.py; `ALIAS` map in harvest.py for known twins. Garbles land in `data/mexlist-suspects.csv` for hand-repair. **When adding OCR text: expect garbles; route uncertain names to review, never mint.**

## Class 6, the mis-flagged real ship
A real ship gets the wrong nationality from a stray context word.
- **Examples:** the Spanish *Aránzazu* flagged "American" (it carried a captured Irishman → "Englishman" in the text); the San Blas fleet mis-flagged from foreigner-aboard records.
- **Tell:** a core-fleet ship with a flag that contradicts its known identity.
- **Guard:** `SHIP_FLAGS` in merge.py is now **authoritative**, the known identity overrides record hints; flag_basis records "attested/inferred". **When adding: add confidently-known ships to SHIP_FLAGS so hints can't override them.**

## Class 7, the retrospective mention / report (not a visit)
A record recalling a past ship, or reporting a rumored one.
- **Examples:** the 1806 measles recap naming the 1803 *Alexander*; the 1807 *Eagle* intelligence warning; Indian/rumor reports of ships at Bodega.
- **Tell:** past-tense recollection, or "noticias de / se dice / dicen los indios."
- **Guard:** `visit_type` = `mention` / `reported?` (MENTIONS set + REPORTED regex in merge.py); excluded from traffic totals. **When adding: a report of a ship is evidence about intelligence, not a visit.**

---

## Standing rule for new data
After ANY new records/volumes/books are ingested, re-run the pipeline, then:
1. Read `data/mexlist-suspects.csv` and any new single-visit clusters.
2. Sort the ship list by n_visits ascending, new 1-visit ships are where fakes hide.
3. Check any new multi-decade or multi-flag cluster (Class 2).
4. Spot-check flags on core-fleet ships (Class 6).
5. Everything uncertain → REVIEW-QUEUE.md, `status=draft`, never a confident row.

---

## Sweep log, 2026-07-27 (the "not a ship at all" pass)
Aodhan flagged that the live list still showed obvious non-ships (e.g. *California*). Re-read every zero-maritime-context cluster against the Bancroft text; sank **24 phantoms / 114 visits** (430→406 ships, 2187→2073 visits). All are now HARD-guarded by `DROPPED_SHIP_IDS` in `check.py` and blocked at harvest by `STOP_NAMES`.

- **HoC-sweep homonyms (11):** `california` (the province, "Who First Saw Alta California?"), `june` (58 visits, the month), `fernando` (the College/Mission San Fernando & King Ferdinand III), `american` (demonym, "an American ship"), `sitka` (the Russian port), `trinidad` (Trinidad Bay), `times` ("Early Times", a book title), `henry`/`edward` (bibliography names, Peirce, Hale), `friend` (the word), `tartar` (mis-parse; the real *Young/Joven Tártaro* is kept separately).
- **C-A / print-list phantoms (13):** `congreso mejicano` (the Mexican Congress), `don` (title fragment), `adela` (an Indian-raid guard record), `grafton` (three deserters arriving overland), `la paloma` (the Martínez prosecution file), `spray` (a company account), `hebe` (a wounding *sumaria*), `tagle` (a person, the *Mercurio* prisoners), `caminante` (a treasury letter), `rita` (a church-state treatise), `rosalia` + `neptuno` (both pulled from one Apodaca free-trade *decree* bundle, Class 1), `peruano` (French-nationals property, 1849).
- **Saved by reading (kept):** `carmen` (real bergantín, C-A 40 ledger) and `clarion` (Gyzelaar's ship, it carried the 1818 Bouchard warning to Santa Bárbara).
- **Still open (separate task):** OCR-garble twins in the Ogden/Bancroft print lists (`actwwo`→Activo, `liclipse`→Eclipse, `caauifrornia`/`califorma`, `iimen`→Ilmen, `fetvorite`→Favorite, `oajaca`→Oaxaca, etc.), Class 5, recoverable to real ships; needs a merge pass, not deletion. Two Class-7 reports to adjudicate: `la independencia` (Cochrane's squadron off Baja) and `el aventurero` (the viceroy's Bouchard dispatch).

## Sweep log, 2026-07-27 (Class 5 OCR-garble merge pass)
Followed the phantom pass by merging garbled print-list/Ogden names into their real ship rather than deleting (recovers the visit). **406→386 ships, 2073→2065 visits.**
- **Merged into an existing real ship (12):** `actwo`+`actwwo`→*activo*, `chirtkov`→*chirikov*, `iimen`→*ilmen*, `taaso`→*tasso*, `loussa`→*louisa*, `maraquita`→*mariquita*, `fetvorite`→*favourite*, `guadidupc`→*guadalupe*, `elizabeih`→*elizabeth*, `vafidalia`→*vandalia*, `plowhoij`→*plough boy*. (garble spelling preserved in `name_variants` as "var:", and in `name_as_written` per visit.)
- **Renamed id (real ship, no canonical in set):** `liclipse`→**eclipse** (Capt. O'Cain's Boston ship, 1806), `oajaca`→**oaxaca**.
- **Dropped as unrecoverable (8):** `oivvi`, `panjir`, `xylon`, `suxden`, `suaanita`, `toidon`, `nadednik`, `apoho`, 1-visit Bancroft-list entries whose OCR left no confident reading; asserting a name would be worse than the refusal. ✅ 2026-12-30: all eight read on the page images (FLAGS-2026-12-30.json): *Xylon*, *Naslednik*, *Toulon*, *Susanita*, *Sweden*, *Oreza* and *Pacific* restored under their printed names; *Apollo* is the whaling frigate already recorded at Santa Cruz in April 1825 (v1378), so its list entry was attached there.
- All encoded in harvest `ALIAS` (merges/renames) and the `check.py` HARD guard (merged + dropped ids can't re-mint).
- **Still open (flagged, untouched):** `caauifrornia`/`califorma`, garbles of "California": confirm whether Ogden's itinerary actually lists a real *California* vessel before restoring (else these are place-phantoms like the sunk `california`). `timorelan`, `baihtl` (=*Baikal*?), `william inttle` (=*William Little*?), `dhualle`, need one source-read each. ✅ 2026-12-28: read on the page images of Bancroft's lists (BANCROFT-LISTS-2026-12-28.json): `baihtl` is *Baikal* (merged into `baikal`); *Timorelan* (Haw. brig, 160 tons, Sta B. Sept. 1826) is printed so; *Dhaulle (or Dolly?)* is printed so.

## Corroboration audit, 2026-07-27 (roster vs. the full Bancroft text)
New capability: all 7 vols of Bancroft's *History of California* are now local plain text (`~/vault/raw/papers/bancroft-history-california/`). Ran a whole-roster reality check: for each of the 398 ships, is its name attested in **any** reliable source, a C-A manuscript citation, a Bancroft marine-list citation, Bancroft's narrative text, or Ogden's itineraries?

**Result: 396/398 corroborated.** Only 2 unresolved, both OCR-mangled Ogden entries (`dhualle` 1829, `william inttle` 1831) that name *some* real hull we can't identify without Ogden's clean catalog, left `draft`, flagged in REVIEW-QUEUE, not asserted. 2 California garbles were identified and cleaned (`caauifrornia`→`california-sanblas`, `califorma`→`california-1845`).

**This is now a re-runnable guard.** After any new ingest, re-run the cross-check (roster name → grep the 7 Bancroft vols + check for a C-A/Ogden citation). Any ship attested by *nothing* is a phantom suspect. Note: Ogden-only ships are legitimately real (Ogden is the authority on the fur-trade traffic Bancroft under-records), corroboration = C-A OR Bancroft OR Ogden, not Bancroft alone.

## Sweep log, 2026-08-04 (flag-floor purge + no-hull sweep; Aodhan-directed)
Trigger: "American-flagged ships in 1785" on the site. Root causes found: (a) era-conflation, early Spanish-period records merged by name into later American ships (*Fama* 1785 → the 1841–46 American *Fama*; the 1790 Nootka *Mercurio* → Eayrs's 1806–26 *Mercury*), then the flag back-fill stamped `usa` onto the early visits; (b) `(unnamed vessel)` rows minted from records that mention no hull at all. **2108→2085 visits; guards HARD 0.**

**First-arrival floors now a HARD guard** (`check.py FLAG_FLOORS`, leaf-verified per FIRSTS.md): spain 1769 · france 1786-09 (Lapérouse) · britain 1792-11-13 (*Discovery*, SF) · usa 1796-10-29 (*Otter*, Monterey) · russia 1806-04-08 (*Juno*, SF) · mexico 1822. Precision-aware (a bare "1796" doesn't violate a 1796-10-29 floor); `sighting`/`reported?`/`mention` rows are exempt (a hull may be sighted offshore before its first port entry). Plus `DROPPED_CA_RECORDS`: 19 C-A records adjudicated non-ship can never re-mint visits.

**Dropped (23 rows, archived with reasons in `data/dropped-visits.csv`):**
- **Leaf-verified drops (2):** v0130, the "1786 Russian ship-captain": C-A 22 n356–57 read 2026-08-04, the entry is **1792** (Loreto series, Set. 12, pp. 560–3), *"aprueba el procedim.to con el capit.o Rusis[?] por haber este llevado dos Indias crist.s"*, a person (likely an Indian *capitán*), **no vessel in the record**; "Ruso" was a misreading. v0125, the "1785 French" row: C-A 3 n185–86 read, Arrillaga→Fages personal letter on Baja canoe-mail/fletes; only hull = the Spanish frigate *Princesa*, Guaymas→San Blas. Neither is a California ship visit.
- **Out of scope / not-CA (2):** v0001 (the 1767 Cádiz *Juno*, Sonora expedition, ship `juno-1767` retired; distinct from the 1806 Russian *Juno*), v0177 (1790 Floridablanca Nootka instructions; anchorage was Nootka, not California).
- **Policy/no-hull phantoms (16, full-abstract-checked against `~/archives-of-california/catalog`):** v0368 (English-conspiracy report, was flagged *usa*), v0184 (Nootka circular), v2125, v0077, v0153, v0169 (*capitancillo* = Indian headman), v0204, v0405, v0796, v1149, v1338, v1570, v1628, v1839, v2116, and v2134 (person-as-ship: "Santiago" in a C-A 46 personal letter).
- **Merged, not lost (3):** v0410 + v0411 + v2123 → **v0373**, the ***Phoenix*** episode: Bancroft HoC I, 537, *"the English merchant vessel Phoenix, Captain Moore… touched at Santa Bárbara in August [1795] from Bengal for supplies"* and left the "Boston lad" sent to San Blas. One visit, four records, flag **britain** (was wrongly *usa* via Ogden-presence inference).

**Reflagged:** v0129 → new ship `fama-1785` (spain; split from the American *Fama*), v0178 *Princesa Real* → spain (the captured *Princess Royal*, Spanish-operated 1790, keeps the British first = Vancouver 1792 honest), v2131 *Betsy* → usa (Winship's brig, per ships table), v1105 *Hermosa Mexicana* → spain (the record itself says "Spanish frigate"), v0478 *Otter* → `sighting` dated 1796-05-28 (offshore, ID inferred; first port entry stays 29 Oct), v0461 → `mention` (a 1796–98 diary, not one usa port-call). Six unsupported flags on unnamed rows cleared to blank (v0953, v0964, v1037, v1798, v1890, v2124, nationality word absent from the full record).

**Citation repair:** 16 rows citing C-A 25 by pre-renumber doc-ids remapped **+463** (the 2026-07-28 ca25 renumber, old d1–49 → d464–512); spot-verified by excerpt↔catalog title match (e.g. v2131 → ca25 d482 "Brig *Betsy*; sick missionaries"). ca20 spot-checked: no drift.

## Sweep log, 2026-08-04b (the *Loo Choo* parse-garble block; Aodhan caught it)
Trigger: *Loo Choo* rows dated decades before the ship existed. **Ogden's actual entry** (local appendix txt, s.v. "Loo Choo, 1847"): ship, 639 tons, Capt. James B. Hatch, owner Wm. Appleton & Co., Boston; one voyage, left New York 26 Sep 1846, **arrived San Francisco 26 Mar 1847** (in port to 25 Apr), **San Pedro 21 May**, **San Diego 21 Jun**, left California July, Boston 8 Nov. Three California calls, 1847 only.

**What broke:** the Ogden harvest failed to recognize ~12 OCR-garbled appendix headers and attached their schedule lines to recognized entries, "Loo Choo, 1847" absorbed **375 staging rows** (330 year-mismatched); **38 leaked into visits.csv** (35 dated 1796/1806/1824 + Monterey/Santa Bárbara/San Blas "1847" calls the entry never made). All 38 dropped (archived in `data/dropped-visits.csv`); the three real calls kept with Ogden's exact dates, flag usa (Boston owner), `status=reviewed`. **2085→2047 visits.**

**New HARD guard** (`check.py`): every Ogden-cited visit's year must fall inside its own entry label's year span (±1), a mis-attached schedule line can never ship again.

**Re-parse debt (the swallowed vessels, headers found in the appendix txt):** Jenny 1794 (line 83) · Garland 1798 (102) · Derby 1807 (265) · Dromo 1809 (319) · Cossack 1817 (604) · Loriot 1833–34 (1015; + garble "Lorwot, 1836" at 1082) · Bolívar Liberator ×3 garbled headers (1035/1052/1190) · Lama 1837–38 + two 1838 trips (1093/1104/1109) · California 1840/1842–44/1845–46 (1139/1181/1217; cf. existing `california-sanblas`/`california-1845`). These vessels' Ogden itineraries are MISSING from the registry (undercount, not corruption), mint them by reading each entry directly, per the leaf-verify rule. Also: one stray year-mismatch row in staging s.v. "O'Cain, 1810-1811" (never merged).

## Sweep log, 2026-08-28 (adjudicating `mexlist-degarble-proposed.csv`, Class 5)

The 61-row degarble queue opened 2026-08-23 had sat un-adjudicated. Verdict: **LIVE, but it must
NOT be applied as a batch.** No rows minted, no rows dropped, `visits.csv` and `ships.csv`
untouched. This entry exists so the queue is not re-opened as if undecided.

**What the queue actually contains.** 61 garbled print-list names, tiered CONFIRMED 13 ·
plausible 11 · AMBIGUOUS 7 · UNRESOLVED 18 · NO CANDIDATE 12. 49 rows carry a proposed reading.
Split by whether that reading already exists in `ships.csv`:

- **23 proposed readings ALREADY name a ship we hold.** These are safe in principle: the garble
  is simply a print-list rendering of a hull already attested from other sources. Recording them
  would be a `name_variants` "var:" merge, the same treatment the 2026-07-27 pass gave
  `actwwo`→*activo*. Not done here: `name_variants` also carries derived visit counts, so writing
  into it is a build concern, not a hand edit.
- **26 proposed readings name NO ship in the set.** Applying these would MINT 26 new hulls out of
  OCR conjecture. Only 4 of the 26 are CONFIRMED tier; the other 22 are plausible, AMBIGUOUS or
  UNRESOLVED.

**Why the tiers do not authorise minting.** The tier measures confidence that the garbled STRING
resolves to a given name. It says nothing about whether that vessel ever came to California. A
CONFIRMED degarble means we are confident `ArmcUa` reads *Amelia*; it is not evidence that an
*Amelia* visited. Minting on that basis is exactly the failure this register's Class 5 standing
rule forbids: *route uncertain names to review, never mint*. It is also the failure retracted the
same day in `5180aad`, where four Bancroft parsers were withdrawn for manufacturing ships out of
masters and citations.

⚠ **Do not confuse this queue with the withdrawn Bancroft parse.** `5180aad` (2026-08-23) deleted
the *Bancroft* print-list parser's generated files. This is the separate *mexlist* degarble queue,
which that commit did not touch and did not supersede. Overlap with the `DROPPED_SHIP_IDS` HARD
guard in `check.py` is **zero**, confirming the queue is live rather than already adjudicated.

**Triage false positives found (3).** `Bowditch`, `Huntress` and `Spy` are listed as garbles at
tier NO CANDIDATE, and all three are already live in `ships.csv`. They are ordinary English vessel
names, not OCR damage. The triage over-flagged them; they need no repair and should stop reading
as unresolved defects.

**If this queue is ever worked:** take the 23 already-attested readings as a `name_variants` merge
through the build, and leave all 26 unattested readings in review. A degarble may recover a NAME.
It may never, on its own, create a VISIT.

## Class 8, the Spanish abbreviation twin *(added 2026-10-08)*
The same hull mints twice because the normaliser folds accents and case but **not Spanish scribal abbreviations**.
- **Examples found:** `Ntra Sra del Rosario` + `Nuestra Señora del Rosario` (one lancha built at San Blas for Mission Todos Santos, $3,902; C-A 22 d282 and C-A 15 d283) · `Ntra. Sra. del Carmen` + `Nuestra Señora del Carmen`.
- **Tell:** two ship_ids that differ only by an abbreviation (`Ntra/Nra`→Nuestra, `Sra/Sa`→Señora, `Sn`→San, `Sta`→Santa, `Sto`→Santo, `Josef`→José, `Ntro`→Nuestro).
- **Guard:** `check_abbreviation_twins()` in `check.py` — expands the abbreviation table before comparing and fails the build (HARD) on any collision. Verified to fire on the real defect before the fix.
- **When adding sources:** Spanish devotional names are the high-risk set; the same hull appears abbreviated in a register and spelled out in a letter.

---

# Audit of 2026-10-08 (pre-Igler review)

**Fixed this pass:**
- `consecuencia` **dropped** — a word lifted from document prose ("en consecuencia de…") in the Bouchard-crew depositions, minted as a hull. Added to `DROPPED_SHIP_IDS`. (Class 1/4)
- `v0115` **dropped** — the 1785–89 Loreto/Californias Cargo-y-Data fiscal account, minted as a *Sutil* visit. The *Sutil* was not built until c. 1791, so the date alone falsifies it. (Class 1)
- Two **Class-8 abbreviation twins merged** (Rosario, Carmen) and the guard added.
- `v2200` **era-split** out of `columbia` → `columbia-mex-1841`: the Bancroft-list garble "Columhiw," a Mexican 55-ton vessel of 1841 with master Manuel Turincio, had been clustered with the North West Company schooner *Columbia* of 1814–17. (Class 2 + Class 5) ✅ 2026-12-28: read on the page images of Bancroft's lists (BANCROFT-LISTS-2026-12-28.json): Bancroft prints this entry *Columbine*; the id is now `columbine`.
- `columbia` **flag corrected** `usa` → `britain`: the cluster's own excerpts call her "the NWC schooner" and "the English schooner" (Capt. Robson/Jennings, Peter Corney first officer). The split removed the ambiguity that had previously justified leaving it unfilled.

**Counts after:** 2,070 visits · 399 ship rows (398 named + unnamed) · 2,897 citations. Guards HARD 0.

**OPEN, needs Aodhan's decision — the flag-semantics question.**
15 ships carry a ship-level `flag_guess` that most of their own visits contradict: `eagle` (usa / 8 russia), `volunteer` (usa / 8 russia), `louisa`, `convoy`, `lydia`, `courier`, `loriot`, `predpriatie`, `enterprise`, and others. **Most are Boston hulls on Russian-American Company contract hunts** — so the visit flag may legitimately encode *operating affiliation* while `flag_guess` encodes *nationality*. CODEBOOK.md defines `flag_basis` (how the flag is known) but **never states which of the two `flag` means**. Until it does, a user filtering by flag gets results that look wrong. **Decide the convention, state it in the codebook, then reconcile.**

**Suspects still unadjudicated:** `baihtl` (probable garble of *Baikal*, an RAC vessel) · `copia` · `wa'oe` · `timorelan` (probable print-list garbles; ✅ 2026-12-28: read on the page images of Bancroft's lists (BANCROFT-LISTS-2026-12-28.json): `baihtl` = *Baikal*, `wa'oe` = *Wave*, *Copia* and *Timorelan* are printed so) · `san jose de filipinas` (the record is an arsenal-warehouse allocation, not a voyage) · `alabama`/`rambler` (share one identical excerpt) · `emilia` · `portsmouth` (likely a real hull with a mis-attached excerpt). Also open: whether *lanchas built at San Blas for missions* belong in a register of visits **to** California.

## Citation-integrity pass, 2026-10-08 (two attempts; read the second)

**ATTEMPT 1 WAS WRONG AND WAS REVERTED.** It assumed the C-A catalogue's `doc_id` was the
authority and re-pointed 404 leaves to match it. A content test then showed the opposite:
at ca1 leaf n20 the catalogue holds doc 13, *"Estado y Reglamento del rancho ... del paquebote
**San Carlos**"* - i.e. the registry's **leaf was right and its doc id was stale**. The blanket
fix would have moved 327 good links off the page that actually names the vessel. Reverted.

**ATTEMPT 2, evidence-based, is what shipped.** For every `ca-record` citation the ship name was
tested against (a) the catalogue record with the cited doc id and (b) the catalogue record(s)
spanning the cited leaf, and whichever **names the vessel** was treated as the reliable half:
| outcome | n | action |
|---|---|---|
| both agree | 870 | left alone |
| **leaf names the ship, doc id stale** | **327** | doc id re-pointed to the record at that leaf |
| doc names the ship, leaf stale | 20 | leaf re-pointed to the document |
| neither names the ship | 177 | aligned to the **leaf** (it proved right 16x more often), marked **UNVERIFIED alignment** in the note |
| no catalogue record at the cited leaf | 3 | aligned to the document |

**Measured result: citations landing on a record that names the ship rose from 70.7% to 93.1%.**
The residual ~90 are records whose summary refers to a vessel without naming it; they are not
necessarily errors. 45 citations still carry a doc id absent from the catalogue (stale numbering,
leaf retained) and are tracked as WARN.
Every corrected citation carries a dated `note` saying what changed and why. 10 of 307 corrected
URLs were spot-tested after the fix: all HTTP 200.

## Flag semantics, resolved by under-claiming (2026-10-08)
15 ships carried a `flag_guess` that most of their own visit records contradicted (`eagle` usa/8 russia, `volunteer` usa/8 russia, `louisa`, `convoy`, `lydia`, `courier`, `loriot`, `predpriatie`, `enterprise`, `columbia`, `california-sanblas`, `leonidas`, `leonor`, `morelos-corvette`, `nieves`). Most are Boston hulls on Russian-American Company contract hunts, where the visit flag plausibly records operating affiliation rather than nationality.
**Decision: do not guess. All 15 ship-level flags BLANKED**, each annotated with the disagreeing counts. Under-claim rather than assert a nationality the records do not agree on. ⚠ CODEBOOK.md still needs to state what `flag` means (hull nationality vs operating affiliation) before these are refilled.

**The disagreeing counts (moved here from `name_variants` on 2026-12-21).** The 10-08 notes had been written into the name field, where `build_ship_pages.py` turned them into page titles and addresses. They now live here:

| ship_id | note |
|---|---|
| california-sanblas | flag blanked 2026-10-08: the vessel's own visit records disagree (usax7); nationality not asserted |
| columbia | North West Company schooner; Capt. Robson/Jennings, Peter Corney 1st officer |
| columbia | flag blanked 2026-10-08: the vessel's own visit records disagree (britainx3, russiax4, usax1); nationality not asserted |
| convoy | flag blanked 2026-10-08: the vessel's own visit records disagree (russiax1, usax6); nationality not asserted |
| courier | flag blanked 2026-10-08: the vessel's own visit records disagree (russiax1, usax2); nationality not asserted |
| eagle | flag blanked 2026-10-08: the vessel's own visit records disagree (russiax8, usax3); nationality not asserted |
| enterprise | flag blanked 2026-10-08: the vessel's own visit records disagree (russiax1, spainx3, usax1); nationality not asserted |
| leonidas | flag blanked 2026-10-08: the vessel's own visit records disagree (mexicox1); nationality not asserted |
| leonor | flag blanked 2026-10-08: the vessel's own visit records disagree (mexicox1); nationality not asserted |
| loriot | flag blanked 2026-10-08: the vessel's own visit records disagree (britainx1, usax5); nationality not asserted |
| louisa | flag blanked 2026-10-08: the vessel's own visit records disagree (russiax1, usax6); nationality not asserted |
| lydia | flag blanked 2026-10-08: the vessel's own visit records disagree (britainx1, russiax3, usax2); nationality not asserted |
| morelos-corvette | flag blanked 2026-10-08: the vessel's own visit records disagree (russiax1); nationality not asserted |
| nieves | flag blanked 2026-10-08: the vessel's own visit records disagree (britainx1, usax1); nationality not asserted |
| predpriatie | flag blanked 2026-10-08: the vessel's own visit records disagree (britainx2, russiax1); nationality not asserted |
| volunteer | flag blanked 2026-10-08: the vessel's own visit records disagree (russiax8, usax4); nationality not asserted |

## Drift guard installed, 2026-10-08 — so this cannot recur silently
`check_citation_drift()` in `check.py` now cross-checks **every** `ca-record` citation against `~/archives-of-california/ca-catalog-export.json`, which is the authority for where a document sits. It runs on every build and is tiered:
- **HARD** — the cited leaf falls outside the catalogue's range for that document. This is the failure that sends a reader to the wrong page; the build fails. *Currently 0.*
- **WARN** — the cited `doc_id` is not in the catalogue at all. These are **stale IDs from an earlier C-A numbering** (the registry cites ca54 d1077/d2013/d4068; the catalogue's ca54 now tops out at 287). The leaf is still the evidence and the link still works, so this is a resolvable-reference problem, not a wrong-page one. *Currently 94 — open work.*
- If the catalogue is not present on the machine the check prints a notice and skips, so the build still runs elsewhere.
**Why drift happened:** the registry harvested its leaf numbers once; the C-A catalogue has been corrected repeatedly since (span defects, missing leaves, errata) and nothing compared the two. It will drift again every time the catalogue is corrected — **the guard is what catches it.**

## Ogden layer verified against the source, 2026-10-08
All 323 `s.v.` references were checked against the **actual text of Ogden's 1941 appendix** (*Identified Vessels Engaged in the California Sea Otter Trade, 1786–1848*), held at `07 Files/Raw/papers/ogden-appendix-identified-vessels-1941.txt`.
- **123 of 124 unique vessel/year keys found in the appendix text.** ✅
- **1 failure: `'CaAuIFrorniA, 1823-1831'`**, an OCR garble of *California* — corrected across 7 citations.
⚠ Ogden's appendix is keyed by vessel and year (*s.v.*), not paginated, so there are no page numbers to verify; the vessel-name match against her own text is the available check and it now passes.

## Known limitation — the evidence links and the BookReader
The C-A items on the Internet Archive are **Bancroft microfilm whose only image derivative is a very large JP2 zip** (e.g. 349 MB for C-A 1). They are **free and not in copyright** (no lending restriction, verified in the IA metadata), but the standard BookReader frequently fails to page them and renders a blank screen.
**Working alternatives, both verified 2026-10-08:**
- IIIF (stable, no server discovery): `https://iiif.archive.org/iiif/{item}%24{leaf}/full/pct:50/0/default.jpg` — returns the leaf as a JPEG.
- BookReader image API (needs `server`/`dir` from `archive.org/metadata/{item}`): `.../BookReader/BookReaderImages.php?id={item}&itemPath={dir}&server={server}&page=n{leaf}&scale=4&rotate=0`.
**Open:** add one of these as a direct-image fallback beside each evidence link, so a reader always sees the leaf.


## Sweep log, 2026-12-21 (leaf reads after the citation audit)
- **v0614 "Eliza" (1798) is the *Otter* (Class 7).** Its only leaf (C-A 10 n17) is Branciforte's letter of 3 Feb 1798 about the "Loter", captain "Mr Dovr" (Ebenezer Dorr), and the 11 English she abandoned in 1796; it never names an Eliza. Moved to `otter` as `visit_type = mention`.
- **v1410 "Asia" and v1411 "Constante" (24 Nov 1825) dropped (Class 1/4)** to `data/dropped-visits.csv`. The cited leaf (C-A 46 n360) names no vessel; "los del escuadrón" is a cavalry squadron. The squadron's real surrender at Monterey is in other visits.
- **Four misidentified names corrected** (see `AUDIT-CITATIONS-2026-12-16.md`): Carmen → Karimoko, Amiga → Tenieya, Apollo → Kreyser, María → Marta. These are Class 5 failures in the other direction: a garble was attached to the wrong real ship.
- Two `name_variants` used " | " instead of "; " (`nuestra senora del carmen`, `nuestra senora del rosario`); fixed, since the page builder splits on ";".

## Sweep log, 2026-12-22 (Class 5 twin merge)
Nine spelling twins were merged into one record each (401 → 392 vessels, 33 visits moved). Each pair was confirmed on content: the same captain, owner or circumstances, usually an Ogden-itinerary spelling against the C-A spelling.
- `o’cain` → `o'cain` (typographic apostrophe)
- `tomas nowlan`, `nowlan` → `thomas nowlan`
- `el senoriano` → `senoriano`
- `ilmen` → `ilmena`
- `clementina` → `clementine`
- `don quijote` → `don quixote`
- `karimoku` → `karimoko` (Bancroft's form)
- `kutusov` → `kutuzov`

Retired page addresses now redirect to the merged page (no-index): the nine twins, plus amiga → tenieya and the two old Carmen and Rosario duplicates.

⚠ **For `merge.py` (vault):** add these to `ALIAS` so a future harvest does not split them again.

**Left separate on purpose:**
- Era-split homonyms: `washington-140t`, `eagle-frigate`, `morelos-corvette`, `columbia-mex-1841` (now `columbine`, 2026-12-28), `fama-1785`, `santa-rosa-1818`.
- Different ships: `constante` vs `constantine`, and `princesa` vs `princesa real`.
- Not yet confirmed by a source, so not merged: `antonio`/`san antonio`, `tomasa`/`tomasa ann`, `joven tartaro`/`tartaro`, `san francisco javier`/`san javier`, `nueva reyna de los angeles`/`reyna`.

Six visit pairs are now flagged as possible duplicates. Each is one port call recorded twice, by Ogden and by C-A (e.g. the O'Cain at Trinidad, 1806). They are left as WARN, as with the other ~150.

## Sweep 2026-12-23 (after an independent check of the 12-21/22 commits)
- **Four duplicate visits dropped** to `data/dropped-visits.csv` (same C-A record, date and event): v1299 (filed as "Diga", ship id `cruiser`) = v1300 Kreyser; v1345 (`enterprise`) = v1346 Predpriatie; v1348 ("Javier Sartar") = v1349 Predpriatie; v2186 = v2185 Lidia. v1345's Bancroft citation was carried over to v1346. Ship id `cruiser` retired into `kreiser` (redirect `ships/diga.html`).
- **Merged ship ids are now guarded:** `scripts/check.py` `MERGED_SHIP_IDS` (the nine of 2026-12-22 plus `cruiser`) is a HARD failure, so a re-harvest cannot split them again.
- **Five links re-pinned** to the leaf that opens the cited document: v2108, v2117, v2118, v2122 (the C-A catalogue re-pinned their records after the links were built; v2118's record is itself one leaf early in the catalogue, reported there) and v0610 (n199, «El Galan»).
- **Flags:** v1300 basis `stated` (the record says "Fragata de guerra Rusa"); v1349 Predpriatie `britain` → `russia`, so both Predpriatie visits are now Russian and the ship-level flag (blanked earlier for 'britainx2, russiax1') is `russia`.
- **Name lists** regenerated from the visits for eight ships whose counts had drifted (columbia, enterprise, lidia, o'cain, predpriatie, san antonio, santa gertrudis, sutil).
- **Still open** (vault `independent-review-2026-12-23.md`): the v1407 drop, v1500/v0277/v0609 re-pointings, "verified" rows that name no hull, unnamed visits whose record names the ship, unmerged twins, joined hulls, the "Index" page, Don Quixote/Plymouth.

## Sweep 2026-12-23 (b): the open items, settled from the leaves
A read-only research pass read about 60 leaves (its 44 proposals, each with the leaf transcription it rests on, are kept in `ADJUDICATION-2026-12-23.json`); applied here, checked by an independent agent before commit.
- **Dropped, no hull on the leaf (9):** v0647, v0698, v0721, v1013, v1015, v1017, v1048, v0008, v0112. Their "verified 2026-12-21" notes had checked only that the citation matched the catalogue, not that a vessel was named.
- **Dropped as duplicates of a visit from the same archive (8):** v1500 (= v1516 Franklin), v0609 (= v0622 Concepción), v1560 (= v1559 Karimoko), v1297 (= v1280 Mentor), v0282 and v0283 (= v0281 Discovery, Nov 1793), v0408 (= v0373 Phoenix), v2185 (= v1043 Lydia); their citations carried over. Duplicates across source families (Ogden or a printed narrative vs the C-A) are left as checker warnings, as before.
- **Re-pointed to the document that names the ship:** v1606 (the brig Andes, Seth Rogers), v0111 (Aránzazu, maize invoiced 28 Aug 1787), v0114 (Santa Gertrudis, 20 May 1790). v0277 rewritten: the Princesa was dismasted off Isla del Carmen (19 Sept 1793), not wrecked at Loreto.
- **Named from the leaf:** v1291 Almira, v1554 Karimoko (San Pedro, Apr 1828), v1608 Clio ("Elio"), v1191 Señoriano, v1466 Blossom, v2108 USS Columbus, v2118 Elizabeth (a mention: a cannon stolen from the wrecked brig), v1282 "Ohagi" (written name only; identity open).
- **Added (5):** the Triton off San Luis Rey and the Morelos at San Diego (Oct 1825, C-A 46 n350–351); the Gideon and Plough Boy with the Almira at San Francisco (Oct 1823); the Russian Apolo at San Francisco (Nov 1823).
- **Ship records:** merged fenix's 1795 visit into phoenix, lidia → lydia, caledonia → chalcedony ("Calcedonia"), cometa → comete, tomasa → thomas nowlan, amies → andes (Bancroft's OCR of "Andes"); split the 1829–30 Brookline (Gale) from the 1846 Brooklyn, the 1825 whaler Apolo from the Russian frigate, the 1842 Chilean Constante, and the 1826 whaler Mercury from Eayrs's Mercury of 1813. Retired ids are in check.py `MERGED_SHIP_IDS`; old pages redirect.
- **Flags:** karimoko → hawaii; Comète (Oct 1827) france; Enterprise 1801 rows usa.
- **Open:** the unnamed brig of C-A 46 d497 (Oct 1825); the identity of "Ohagi"; v2132's year (inferred 1801); the place behind "aquel Pto" (v1191); id `elizabeth` still joins the 1846 whaler (v2061) and the 1847–48 brig. ✅ 2026-12-28: the d497 brig (C-A 46 n350, read on the leaf) is noted on the Morelos visit v2274 as possibly the Morelos; the 1846 whaler is now `elizabeth-whaler-1846` (Bancroft V p. 577 prints two Elizabeths); 'Ohagi' stays unnamed (the row's 4 Jan. 1823 is the record's date, per the codebook).
