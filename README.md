# ION GNSS+ 2026 Paper Explorer

The 39th International Technical Meeting of the Satellite Division of the Institute of Navigation took place in Orlando, Florida, September 14–18, 2026.

## What is included

The [published table of contents](https://www.ion.org/publications/browse.cfm?proceedingsID=175) has 262 main-volume papers spanning pages 1–3,647. Each title and page range was checked against the [publisher metadata via Crossref](https://api.crossref.org/works?filter=prefix:10.33012,from-pub-date:2026-09-01,until-pub-date:2026-12-31&rows=0). The index includes 1,218 author credits and 262 DOI links. It excludes supplementary records and unpublished talks. Author institutions are unavailable in this bibliographic deposit.

The [technical programme](https://www.ion.org/gnss/program.cfm) supplies 38 session groups. The printed schedule, pages 14 and 16–27, was reconciled with the session pages. For changed titles, topic and byline were checked. The published title is used for search. When listed in more than one slot, a paper has a single primary listing, giving preference to an in-person talk over an alternate slot. The schedule describes planned participation.

- 190 in-person papers have a scheduled start in Orlando local time.
- 34 alternates have session information only. They may have replaced other presentations.
- 38 on-demand papers have a session category without a talk time, room or day. Day filters exclude them.

The default order follows the proceedings. The numeric record ID is the final part of the DOI. No paper text, contact information or recordings are included.

## Rebuild

Use Python 3.10 or later. Install `requests`, run `python build.py`, then preview with `python -m http.server 8000`. An optional `--metadata` argument accepts the Crossref items array. The script includes a reviewed first-page-to-session mapping and checks page continuity, record counts, session assignments and duplicate time slots. Review the mapping before adapting it to another edition.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/iongnss2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/iongnss2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
