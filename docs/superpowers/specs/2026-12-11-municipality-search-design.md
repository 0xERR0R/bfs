# Swiss municipality search

## Language and appearance

Use English for all project-authored content: filenames, documentation, commands, CSV headers, code, comments, workflow names, and interface text. Preserve official municipality names, including accents and multilingual spellings, and the two-letter canton codes.

Use a dark theme by default, regardless of the operating system setting. Place a single search field labelled “Municipality or BFS number” on a charcoal background. Use off-white text, a restrained red accent, and a clearly visible keyboard focus ring. Keep the layout in one column on mobile and desktop. Align names on the left and BFS numbers on the right using tabular digits so the numbers are easy to scan. Maintain at least 4.5:1 contrast for normal text, including secondary labels.

## Search behaviour

Search on every keystroke, starting with the first character. Show up to five results directly below the field in the form `Zuchwil (SO) 2534`. If an official name already ends with its canton code, display that code only once. Below the results, display the data source and the snapshot date.

For numeric queries, rank an exact BFS number before prefix matches. For names, rank exact matches and word prefixes before fuzzy matches. Ignore case and accents when matching, and tolerate a missing letter in a prefix. Both `2534` and `Zucw` must return Zuchwil first. An empty field shows no results; an unsuccessful search displays “No municipalities found.”

## Data source and manual updates

Start implementation by importing the current snapshot from the [official Swiss municipality register](https://www.agvchapp.bfs.admin.ch/de/state/query). The [CSV snapshot for 11 December 2026](https://www.agvchapp.bfs.admin.ch/api/communes/snapshot?date=11-12-2026) illustrates the source format. `make update-data` selects today's date in Switzerland; `make update-data DATE=2026-12-11` selects a specific date. A Python 3 standard-library script reads the CSV and follows parent records to determine each municipality's canton. Exclude districts, lake areas, and areas outside municipalities.

Write `data/municipalities.csv` as UTF-8, comma-separated, sorted by numeric BFS number, with the header `bfs,municipality,canton`. Example: `2534,Zuchwil,SO`. Store the snapshot date and source URL alongside the file. Before replacing the existing dataset, validate required fields, unique BFS numbers, and coverage of all 26 cantons. A failed download or invalid snapshot must leave the previous data intact.

The README must list Make and Python 3 as prerequisites, link to the register and direct CSV download, explain the source date format and the output schema, and show both import commands. Explain how to review the diff and version the data and metadata together.

## Build and deployment

On each push to `main`, GitHub Actions validates the checked-in data, builds a single `index.html`, and deploys it to GitHub Pages. Embed CSS, JavaScript, and municipality data. The build does not contact the register. Once opened, the page searches entirely in memory, without network requests, external fonts, frameworks, or package installation. Document the one-time selection of “GitHub Actions” as the Pages source.

## Acceptance checks

Check numeric lookup, missing-letter lookup, empty input, no matches, canton suffixes, and the five-result limit. Open the built HTML locally without network access and verify that search works. Verify dark rendering under a light system preference, text contrast and keyboard focus. A failed import must preserve the previous dataset; invalid data must prevent deployment.
