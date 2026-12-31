#!/usr/bin/env python3
"""Build guards (v0.2). Hard failures block the site build; warnings print.
1. schema/vocab vs the codebook  2. every row >=1 parseable citation
3. date sanity  4. dedup (same ship+anchorage+overlapping span w/o note) -> warn
"""
import csv, json, re, sys, os, unicodedata, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAGS = {'', 'spain', 'usa', 'russia', 'britain', 'mexico', 'france', 'hawaii', 'chile', 'peru', 'ecuador', 'argentina'}
VTYPES = {'port-call', 'port-call?', 'offshore-presence', 'resident', 'sighting',
          'reported?', 'mention', 'unlocated'}
STATUS = {'draft', 'reviewed', 'verified'}
# Ship ids retired by merging two records of one vessel (2026-12-22/23). A visit carrying
# one of these would split the vessel again (e.g. after a re-harvest); point it at the new id.
MERGED_SHIP_IDS = {
    # 2026-12-28: ids minted from OCR-garbled names in Bancroft's vessel lists
    'nue': 'nile',
    'baihtl': 'baikal',
    'boxana': 'roxana',
    'affiance': 'alliance',
    'columbia-mex-1841': 'columbine',
    'mona': 'morea',
    "wa'oe": 'wave',
    "o’cain": "o'cain", 'tomas nowlan': 'thomas nowlan', 'nowlan': 'thomas nowlan',
    'el senoriano': 'senoriano', 'ilmen': 'ilmena', 'clementina': 'clementine',
    'don quijote': 'don quixote', 'karimoku': 'karimoko', 'kutusov': 'kutuzov',
    'cruiser': 'kreiser',
    'amies': 'andes', 'caledonia': 'chalcedony', 'cometa': 'comete', 'lidia': 'lydia',
    'tomasa': 'thomas nowlan',
}

# Sunk phantoms, non-ships adjudicated out (2026-07-27, see FALSE-POSITIVE-REGISTER.md).
# A HARD guard so a re-harvest or stray row can never re-mint them. Read the Bancroft
# text: each of these is a place / month / demonym / person / policy, not a hull.
DROPPED_SHIP_IDS = {
    # HoC narrative-sweep homonyms
    'california', 'june', 'fernando', 'american', 'sitka', 'trinidad',
    'times', 'henry', 'friend', 'edward', 'tartar',
    # C-A / print-list phantoms (policy bundles, person-names, mis-parses)
    'congreso mejicano', 'don', 'adela', 'grafton', 'la paloma', 'spray',
    'hebe', 'tagle', 'caminante', 'rita', 'rosalia', 'neptuno', 'peruano',
    # 2026-07-27 OCR garbles: merged into a real ship (must not re-mint as their own row)
    'actwo', 'actwwo', 'chirtkov', 'iimen', 'taaso', 'loussa', 'maraquita',
    'fetvorite', 'guadidupc', 'elizabeih', 'vafidalia', 'plowhoij', 'liclipse', 'oajaca',
    # 2026-07-27 unrecoverable print-list garbles (no confident reading, asserted nothing)
    'oivvi', 'panjir', 'suxden', 'suaanita', 'toidon', 'nadednik', 'apoho',
    # ('xylon' removed 2026-12-30: Bancroft V p. 581 prints Xylon; the vessel is restored. The other seven
    #  are now restored or attached under their printed names, so these garbled ids stay retired.)
    # 2026-07-27 queue-resolution drops (mis-parses / place-names)
    'net-siut','tester','vinas','san francisco','santa barbara','bruja','reisos','ynez','cadiac','la elisa','tic-me-mash','javier sartar','diga',
    # 2026-08-04 phantom purge: the 1767 Cadiz Juno (never in CA; distinct from the 1806 Russian Juno)
    'juno-1767',
    # 2026-10-08 audit: a word lifted from document prose ('en consecuencia de...') in the
    # Bouchard-crew depositions (C-A), minted as a hull. Class 1/4.
    'consecuencia',
    # 2026-10-08 audit: Spanish abbreviation twins, merged into their spelled-out form (Class 8)
    'ntra sra del rosario', 'ntra. sra. del carmen',
}
# 2026-08-04: C-A records adjudicated as NON-ship documents (policy/person/no-hull; see
# FALSE-POSITIVE-REGISTER.md). A re-harvest must not re-mint visits from them.
DROPPED_CA_RECORDS = {
    ('1','2'), ('4','141'), ('4','187'), ('6','87'), ('13','103'), ('14','191'),
    ('15','173'), ('16','34'), ('16','467'), ('17','334'), ('18','22'), ('18','32'),
    ('18','388'), ('20','254'), ('22','2044'), ('46','107'), ('48','82'),
    ('55','208'), ('63','433'),
}
# First documented arrival per flag, leaf-verified (FIRSTS.md). A flagged visit dated
# provably BEFORE its nation's first hull in California is a phantom or a mis-flag.
# Precision-aware: a bare '1796' does not violate the '1796-10-29' floor; '1796-05' does.
FLAG_FLOORS = {
    'spain':   '1769',        # San Carlos / San Antonio, San Diego 1769 (registry scope opens)
    'france':  '1786-09',     # Laperouse's Boussole & Astrolabe, Monterey, Sept 1786
    'britain': '1792-11-13',  # Vancouver's Discovery, San Francisco (C-A 54 d1077 leaf-verified)
    'usa':     '1796-10-29',  # Otter (Dorr), Monterey (HoC I + C-A 24 leaf-verified)
    'russia':  '1806-04-08',  # Juno (Rezanov), San Francisco (C-A 12 d100 leaf-verified)
    'mexico':  '1822',        # adhesion year; first flag-confirmed hull = Morelos 1825
}
def _before_floor(date, floor):
    """True only if `date` is provably earlier than `floor` at its own precision."""
    if not date: return False
    dp, fp = date.split('-'), floor.split('-')
    for a, b in zip(dp, fp):
        if a < b: return True
        if a > b: return False
    return False  # equal at the row's precision -> not provably before
# 2026-08-24: Spain had no California trade after independence (1821), and Bancroft records
# zero Spanish vessels in HoC III-V. A PORT-LEVEL spain flag dated 1822+ is a harvest artifact
# (the Phase-0 harvester read Spanish-LANGUAGE records as Spanish-FLAG). A HARD ceiling, the
# mirror of FLAG_FLOORS, with an explicit allowlist for the one genuine case. mention/sighting/
# reported? are exempt (a *reported* Spanish-warship threat is legitimately flagged spain).
SPAIN_POST1821_OK = {'v1389', 'v1393'}  # the Navio Asia capitulation at Monterey, 1825
hard, warn = [], []
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'visits.csv'))))
seen_ids = set()
spans = {}
for r in rows:
    vid = r['visit_id']
    if r['ship_id'] in MERGED_SHIP_IDS:
        hard.append(f"{vid}: ship_id {r['ship_id']!r} was merged into {MERGED_SHIP_IDS[r['ship_id']]!r}")
    if r['ship_id'] in DROPPED_SHIP_IDS:
        hard.append(f"{vid}: sunk-phantom ship_id {r['ship_id']!r}, a non-ship; must not be re-minted")
    if vid in seen_ids: hard.append(f"duplicate visit_id {vid}")
    seen_ids.add(vid)
    if r['flag'] not in FLAGS: hard.append(f"{vid}: bad flag {r['flag']!r}")
    if r['visit_type'] not in VTYPES: hard.append(f"{vid}: bad visit_type {r['visit_type']!r}")
    if r['status'] not in STATUS: hard.append(f"{vid}: bad status {r['status']!r}")
    # sightings/mentions/reports may legitimately precede a first PORT entry (e.g. the
    # Otter sighted offshore May 1796); port-level visit types may not.
    if (r['flag'] in FLAG_FLOORS and r['visit_type'] not in ('sighting', 'reported?', 'mention')
            and _before_floor(r['date_from'], FLAG_FLOORS[r['flag']])):
        hard.append(f"{vid}: flag {r['flag']!r} dated {r['date_from']}, before that nation's first "
                    f"documented hull in California ({FLAG_FLOORS[r['flag']]}); phantom or mis-flag")
    if (r['flag'] == 'spain' and r['visit_type'] not in ('sighting', 'reported?', 'mention')
            and r['date_from'][:4].isdigit() and int(r['date_from'][:4]) >= 1822
            and vid not in SPAIN_POST1821_OK):
        hard.append(f"{vid}: spain flag dated {r['date_from']} (post-1821), Spain had no California "
                    f"trade after independence; harvest artifact, or add to SPAIN_POST1821_OK if genuine")
    try:
        c = json.loads(r['citations'])
        if not c: hard.append(f"{vid}: no citations")
        for cit in c:
            if cit.get('type') == 'ca-record' and (str(cit.get('ca')), str(cit.get('doc'))) in DROPPED_CA_RECORDS:
                hard.append(f"{vid}: cites C-A {cit['ca']} d{cit['doc']}, adjudicated a non-ship record; must not be re-minted")
            # 2026-08-04 Loo Choo lesson: the Ogden harvest attached swallowed entries' schedule
            # lines to the wrong vessel. An Ogden citation's own entry label ("s.v. 'Name, YEARS'")
            # must contain the visit's year (+/-1 for season overlap).
            if cit.get('type') == 'ogden' and r['date_from'][:4].isdigit():
                m = re.search(r"s\.v\. '[^']+?,\s*([0-9][0-9\-, ]*)'", cit.get('ref', ''))
                if m:
                    yrs = set()
                    for a, b in re.findall(r'(\d{4})(?:-(\d{2,4}))?', m.group(1)):
                        a = int(a); b = int(b) if len(b) == 4 else (int(str(a)[:2] + b) if b else a)
                        yrs.update(range(a, b + 1))
                    vy = int(r['date_from'][:4])
                    if yrs and not (min(yrs) - 1 <= vy <= max(yrs) + 1):
                        hard.append(f"{vid}: dated {vy} but its Ogden entry covers {sorted(yrs)}, mis-attached schedule line")
    except Exception:
        hard.append(f"{vid}: unparseable citations")
    for d in (r['date_from'], r['date_to']):
        if d and not (d[:4].isdigit() and 1500 <= int(d[:4]) <= 1850):
            hard.append(f"{vid}: bad date {d!r}")
    if r['date_from'] and r['date_to'] and r['date_from'][:4] > r['date_to'][:4]:
        hard.append(f"{vid}: date_from > date_to")
    if r['ship_id'] != '(unnamed vessel)' and r['anchorage'] and r['date_from']:
        k = (r['ship_id'], r['anchorage'], r['date_from'][:4])
        if k in spans and not r['sources_disagree']:
            warn.append(f"{vid}: possible dup of {spans[k]} ({k})")
        spans[k] = vid
# --- Class 8 guard (added 2026-10-08): the SPANISH ABBREVIATION TWIN -------------
# 'Ntra. Sra. del Rosario' and 'Nuestra Senora del Rosario' are one hull. The alias
# matcher folds accents and case but not scribal abbreviations, so the same vessel
# minted twice. Expand abbreviations BEFORE comparing, and fail the build on collision.
_ABBREV = [
    (r'\bntra\b|\bnra\b', 'nuestra'), (r'\bsra\b|\bsa\b', 'senora'),
    (r'\bsn\b', 'san'), (r'\bsta\b', 'santa'), (r'\bsto\b', 'santo'),
    (r'\bjosef\b', 'jose'), (r'\bntro\b', 'nuestro'),
]
def _expand(name):
    import unicodedata
    n = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()
    n = re.sub(r'[^a-z0-9 ]', ' ', n)
    for pat, rep in _ABBREV:
        n = re.sub(pat, rep, n)
    return re.sub(r'\s+', ' ', n).strip()

def check_abbreviation_twins(ships):
    """HARD: no two ship_ids may collide once Spanish abbreviations are expanded."""
    seen, errs = {}, []
    for s in ships:
        k = _expand(s['ship_id'])
        if k in seen:
            errs.append("abbreviation twin: %r and %r both normalise to %r"
                        % (seen[k], s['ship_id'], k))
        seen[k] = s['ship_id']
    return errs

# --- Citation-drift guard (added 2026-10-08) --------------------------------------
# WHY THIS EXISTS. Every `ca-record` citation names a leaf in the Archives of California.
# The C-A catalogue is the AUTHORITY for which leaf a document sits on, and that catalogue
# keeps being corrected (span defects, missing leaves, errata). This registry harvested its
# leaf numbers once and they went stale: an audit on 2026-10-08 found 404 of 1,762
# comparable citations (23%) pointing OUTSIDE the catalogue's range for the document
# they cite - whole volumes wrong (ca1, ca11, ca25, ca47 at 100%). Clicking "evidence"
# and landing on the wrong leaf is worse than having no link. This guard makes that
# class of drift impossible to reintroduce silently.
#
# It degrades gracefully: if the catalogue is not on this machine the check is skipped
# with a notice rather than failing the build.
CA_CATALOGUE = os.path.expanduser('~/archives-of-california/ca-catalog-export.json')

def _leaf_range(scan):
    ns = [int(m) for m in re.findall(r'n(\d+)', scan or '')]
    return (min(ns), max(ns)) if ns else None

def check_citation_drift(rows):
    """Returns (hard, warn).

    HARD  = the citation names a leaf OUTSIDE the catalogue's range for that document.
            That link sends a reader to the wrong page; it must never ship.
    WARN  = the cited doc_id is not in the catalogue at all. These are stale IDs from an
            earlier C-A numbering (e.g. ca54 d1077/d2013/d4068 against a catalogue whose
            ca54 now tops out at 287). The LEAF in these rows is still the evidence, so the
            link works; only the doc reference cannot be resolved. 94 as of 2026-10-08.
    """
    if not os.path.exists(CA_CATALOGUE):
        print("  note: C-A catalogue not found, citation-drift check SKIPPED")
        return [], []
    cat = {}
    for r in json.load(open(CA_CATALOGUE)):
        cat[(str(r.get('ca_volume')), str(r.get('doc_id')))] = str(r.get('scan') or '')
    errs, stale, checked = [], [], 0
    for r in rows:
        try:
            cites = json.loads(r['citations'] or '[]')
        except Exception:
            continue
        for c in cites:
            if c.get('type') != 'ca-record':
                continue
            key = (str(c.get('ca')), str(c.get('doc')))
            if key not in cat:
                stale.append("%s: cites ca%s-d%s, a doc id not in the current C-A catalogue "
                             "(stale numbering; leaf retained)" % (r['visit_id'], key[0], key[1]))
                continue
            want, got = _leaf_range(cat[key]), _leaf_range(c.get('scan'))
            if not want or not got:
                continue
            checked += 1
            if not (got[0] >= want[0] - 1 and got[1] <= want[1] + 1):
                errs.append("%s: ca%s-d%s cites leaf %s but the catalogue has %s (drift)"
                            % (r['visit_id'], key[0], key[1], c.get('scan'), cat[key]))
    print("  citation-drift: %d ca-record leaves checked against the C-A catalogue "
          "| %d wrong-leaf | %d stale doc id" % (checked, len(errs), len(stale)))
    stale.extend(check_excerpt_doc(rows))
    return errs, stale

# --- Excerpt-doc guard (added 2026-12-16) ------------------------------------------
# WHY THIS EXISTS. The leaf check above cannot see a neighbour mix-up: two calendar
# documents often share one leaf, so citing d403 when the visit was built from d404 lands
# on the right leaf and passes. An audit on 2026-12-16 found 99 such citations (the visit's
# own excerpt was the calendar summary of a different document, usually the next one, or
# of a document whose ID had been renumbered); 90 were corrected. This guard WARNS when a
# visit's excerpt is another document's summary and no citation in the visit names that
# document. WARN, not HARD: a hand-written excerpt can legitimately echo a neighbour.
def _norm(s):
    # 2026-12-21: drop the catalogue's verification stamp ("✓ VERIFIED vs scan n58
    # (2026-07-06): ...") so a stamped summary still matches the excerpt taken from it.
    # Without this the guard missed v1790 and v1770, whose source summaries carry the stamp.
    s = re.sub(r'^\s*✓?\s*VERIFIED vs scans? [^:]*:\s*', '', s or '')
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()

def check_excerpt_doc(rows):
    if not os.path.exists(CA_CATALOGUE):
        return []
    by_vol = {}
    for r in json.load(open(CA_CATALOGUE)):
        s = _norm(r.get('summary'))
        if len(s) >= 50:
            by_vol.setdefault(str(r.get('ca_volume')), []).append((str(r.get('doc_id')), s[:50]))
    out = []
    for r in rows:
        exc = _norm(r.get('excerpt'))[:50]
        if len(exc) < 50:
            continue
        try:
            cites = [c for c in json.loads(r['citations'] or '[]') if c.get('type') == 'ca-record']
        except Exception:
            continue
        cited = {(str(c.get('ca')), str(c.get('doc'))) for c in cites}
        for vol in {str(c.get('ca')) for c in cites}:
            src = [d for d, s in by_vol.get(vol, []) if s == exc]
            if len(src) == 1 and (vol, src[0]) not in cited:
                out.append("%s: excerpt is the calendar summary of ca%s-d%s, which no citation names "
                           "(neighbour mix-up?)" % (r['visit_id'], vol, src[0]))
    print("  excerpt-doc: %d visit(s) whose excerpt belongs to an uncited document" % len(out))
    # Duplicate-citation guard (added 2026-12-21). Two citations in one visit naming the
    # same document AND leaf are a symptom of a bad re-alignment: on 2026-10-08 two
    # different stale IDs in v0738 and v0744 were both "aligned" to the same wrong
    # document, leaving identical pairs that the leaf check passed.
    dups = []
    for r in rows:
        try:
            cites = [c for c in json.loads(r['citations'] or '[]') if c.get('type') == 'ca-record' and c.get('doc')]
        except Exception:
            continue
        seen = collections.Counter((str(c.get('ca')), str(c.get('doc')), str(c.get('scan'))) for c in cites)
        for (vol, doc, scan), n in seen.items():
            if n > 1:
                dups.append("%s: cites ca%s-d%s (%s) %d times (duplicate citation; was one meant to be a different document?)"
                            % (r['visit_id'], vol, doc, scan, n))
    print("  duplicate-cite: %d visit(s) citing the same document twice" % len(dups))
    # Missing-link guard (added 2026-12-21): 92 ca-record citations had no url, so a reader
    # could not reach the cited leaf. The catalogue knows every document's item and leaf.
    nolink = []
    for r in rows:
        try:
            cites = [c for c in json.loads(r['citations'] or '[]') if c.get('type') == 'ca-record']
        except Exception:
            continue
        for c in cites:
            if c.get('doc') and not c.get('url'):
                nolink.append("%s: ca%s-d%s has no link to its leaf (build it from the catalogue's ia_url)" % (r['visit_id'], c.get('ca'), c.get('doc')))
    print("  missing-link: %d ca-record citation(s) without a url" % len(nolink))
    return out + dups + nolink

# run the Class-8 guard before reporting
try:
    _ships = list(csv.DictReader(open(os.path.join(ROOT,'data','ships.csv'))))
except Exception:
    _ships = list(csv.DictReader(open('data/ships.csv')))
for _e in check_abbreviation_twins(_ships):
    hard.append(_e)
_drift_hard, _drift_warn = check_citation_drift(rows)
hard.extend(_drift_hard)
warn.extend(_drift_warn)

# ships.csv must agree with visits.csv (2026-12-23: four visits were dropped and three
# ships kept counts and name lists that no longer matched the data)
import collections as _co, re as _re
_by = _co.defaultdict(list)
for _r in rows:
    _by[_r['ship_id']].append(_r)
_ids = {s['ship_id'] for s in _ships}
for _sid in sorted(set(_by) - _ids):
    hard.append(f"ship_id {_sid!r} has visits but no row in ships.csv")
for _s in _ships:
    _vs = _by.get(_s['ship_id'], [])
    if not _vs:
        hard.append(f"ships.csv row {_s['ship_id']!r} has no visits")
        continue
    if str(len(_vs)) != (_s.get('n_visits') or '').strip():
        hard.append(f"{_s['ship_id']}: n_visits {_s.get('n_visits')} but {len(_vs)} visits")
    _ys = sorted(int(m.group(1)) for m in (_re.match(r'(\d{4})', d or '') for v in _vs
                                           for d in (v['date_from'], v.get('date_to'))) if m)
    if _ys and (str(_ys[0]) != (_s.get('first_seen') or '').strip() or str(_ys[-1]) != (_s.get('last_seen') or '').strip()):
        hard.append(f"{_s['ship_id']}: first/last {_s.get('first_seen')}-{_s.get('last_seen')} but visits run {_ys[0]}-{_ys[-1]}")
    if _s['ship_id'] != '(unnamed vessel)':
        _tot = sum(int(x) for x in _re.findall(r'\((\d+)\)', _s.get('name_variants') or ''))
        if _tot != len(_vs):
            warn.append(f"{_s['ship_id']}: name_variants count {_tot} but {len(_vs)} visits")

print(f"guards: {len(rows)} rows | HARD {len(hard)} | warn {len(warn)}")
for h in hard[:15]: print("  HARD:", h)
if warn: print(f"  (first warns) " + "; ".join(warn[:5]))
if hard: sys.exit(1)