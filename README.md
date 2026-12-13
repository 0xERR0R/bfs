# Swiss municipality index

Type `2534` or `Zucw` to find **Zuchwil (SO) 2534**. Search runs entirely in memory and shows up to five municipalities. The page includes its own data, scripts and styles and works from a local file.

## Build and preview

From the repository root, run `make build` and open `dist/index.html` in a browser. Use Make and Python 3.9+ with system time zone data. No package installation is required. To run the tests, use `make test` with Node.js 20+ available.

## Update the official data

The Swiss Federal Statistical Office publishes the [official municipality register](https://www.agvchapp.bfs.admin.ch/de/state/query). Its [CSV snapshot endpoint](https://www.agvchapp.bfs.admin.ch/api/communes/snapshot?date=11-12-2026) takes a date in **DD-MM-YYYY** format. The download includes canton and district rows as well as municipalities; it is not the site's three-column CSV.

To download **and convert** the register, run one of these commands:

```sh
make update-data                  # Today's date in Switzerland
make update-data DATE=2026-12-11  # A specific snapshot (YYYY-MM-DD)
```

The importer resolves municipality → district → canton, checks numbers and canton coverage, and writes `data/municipalities.csv` in UTF-8, sorted by numeric BFS number:

```csv
bfs,municipality,canton
2534,Zuchwil,SO
```

`data/snapshot.json` records the date, source URL and row count. Run `git diff -- data`, then `make test` and `make build`. Commit the CSV and metadata **together**. Builds and searches use the repository snapshot; they never download newer data automatically.

## Publish on GitHub Pages

Select **Settings → Pages → Build and deployment → Source → GitHub Actions** once. Each push to `main` runs the tests, validates the snapshot, builds `dist/index.html`, and deploys it to Pages. Check the **Publish municipality index** workflow in the Actions tab for the published URL.

The same workflow checks BFS daily at 04:17 UTC using today's date in Switzerland. If the municipality CSV is unchanged, it skips the commit and deployment, even if the snapshot date differs. If the CSV changes, it tests and builds the page, pushes both snapshot files to `main`, and publishes the build. This requires `main` to be the default branch and repository rules to allow the workflow to push to it. If publication fails after the commit, manually run **Publish municipality index** on `main` to publish the saved snapshot.
