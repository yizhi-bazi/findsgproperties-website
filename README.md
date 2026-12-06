# FindSGProperties.com

Static website for FindSGProperties.com, published with GitHub Pages.

## How it updates

`.github/workflows/site.yml` runs every night at 2:30am Singapore time (and on every change):

1. `scripts/update_data.py` downloads the latest HDB resale prices from data.gov.sg and URA private
   residential transactions (using the `URA_ACCESS_KEY` repository secret), and writes summaries to `data/`.
2. `src/build.py` rebuilds every page from `src/data.py`.
3. The site is published to GitHub Pages.

To run it now: **Actions** tab → **Update data and publish site** → **Run workflow**.

## Editing content

Listings, new launches, news and contact details live in `src/data.py`. Edit it, commit, and the
site rebuilds automatically.

## Data sources

- HDB resale flat prices: data.gov.sg (Housing & Development Board)
- Private residential transactions: URA Data Service (caveats lodged, last 5 years)
