# Thomas J. Snyder Research Atlas

Build the data bundle from the project root:

```bash
python3 scripts/build_research_site_data.py
```

You can open [index.html](/Users/nathaniyer/Desktop/Tom/site/index.html) directly because the build also writes `site/data/site-data.js`.

If you prefer serving the project root and opening `/site/`:

```bash
python3 -m http.server 8123
```

The site expects to resolve links back into `../papers`, `../other`, and `../tom_snyder_datasets`, so if you do serve it, serve from the project root rather than from `site/` directly.
