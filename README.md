# OpenPulse: Smart Web Data Intelligence and Change Detection Platform

OpenPulse collects public information from web pages, RSS/Atom feeds and sitemaps,
stores it as structured data and shows what is new or has changed.

## Problem statement
Checking many websites by hand is slow, and small edits are easy to miss.

## Objectives
Collect responsibly, structure the data, detect changes and present them clearly.

## Features
- HTML, RSS/Atom and sitemap extraction
- Cleaning, URL normalisation, validation and de-duplication
- Change detection with the previous version kept
- Keyword (rule-based, **not** machine learning) categorisation
- Dashboard with search, filters, charts, details, CSV/JSON export
- Offline demo mode with invented data in a separate database

## Technology
Python 3.11+, Requests, BeautifulSoup, Feedparser, Pandas, SQLite, Streamlit, Plotly, Pytest.

## Architecture and folders
See [docs/architecture.md](docs/architecture.md).

    app.py        dashboard
    core/         extraction, cleaning, storage, export, scheduling
    config/       settings and sources
    data/         sample records and fixtures
    tests/        Pytest suite
    utils/        logging and validation

## Install and run (Windows PowerShell)

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

If activation is blocked, run `Set-ExecutionPolicy -Scope Process RemoteSigned` first.
Optional settings: `Copy-Item .env.example .env`.

The app opens in demo mode. Turn **Demo mode** off and choose **Run extraction now**
for real data. Switch light/dark in the top-right menu under Settings.

## Configure websites
Edit `config/sources.json`. Each entry has `name`, `type` (`rss`, `html`, `sitemap`),
`url` and `enabled`. For a listing page, add `"item_selector": "article"` (any CSS
selector). Check each site's terms before enabling it. Keep names unique and stable.

## Scheduling

    python -m core.scheduler               # run once
    python -m core.scheduler --minutes 60  # repeat (minimum 15); Ctrl+C stops

Run only one scheduler at a time.

## Tests

    python -m pytest

## Screenshots
Run the app, capture each view into `docs/screenshots/`, then link the images here.

## Limitations and future enhancements
JavaScript-rendered pages and sitemap index files are not supported, and removed
pages are not flagged. Ideas: ML classifier, email alerts, diff view, per-source schedules.

## Ethical scraping
Use public pages only. OpenPulse checks robots.txt, waits between requests to a host
and identifies itself. Never bypass logins, CAPTCHAs or access controls. Follow site
terms and copyright, and avoid collecting personal data.

## Upload to GitHub
Create an empty repository on github.com, then:

    git init
    git add .
    git commit -m "Initial OpenPulse release"
    git branch -M main
    git remote add origin https://github.com/YOUR-USERNAME/openpulse.git
    git push -u origin main
