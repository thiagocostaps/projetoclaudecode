# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

There are no test, lint, or build commands configured.

## GitHub Repository

**Repository:** https://github.com/thiagocostaps/projetoclaudecode

**Automatic sync:** Every file edit made by Claude Code is automatically committed and pushed to GitHub via a PostToolUse hook configured in `.claude/settings.local.json`. No manual `git push` needed.

**GitHub CLI path (Windows):** `"C:\Program Files\GitHub CLI\gh.exe"`
**Authenticated user:** `thiagocostaps`

To push manually:
```bash
git add . && git commit -m "message" && git push
```

## Architecture

This is a **single-file Streamlit app** (`app.py`) — a financial dashboard for Brazilian stock market analysis. All logic lives in that one file.

**Data flow:**
1. `load_data()` (cached with `@st.cache_data`) fetches historical OHLCV data from Yahoo Finance via `yfinance`
2. Sidebar filters (stock multi-select + date range) narrow the dataset
3. Processed data is rendered in three sections: performance metric cards, a raw historical price chart, and a base-100 normalized comparative performance chart

**Key constants at the top of `app.py`:**
- `TICKERS` — maps display names to Yahoo Finance ticker symbols (e.g. `"PETR4.SA"`)
- `COLORS` — per-ticker hex colors used consistently across all charts

**Charting:** All charts use Plotly (`plotly.graph_objects`). The comparative chart normalizes prices to 100 at the start of the selected period so stocks can be compared on equal footing.

**Adding a new stock:** Add an entry to both `TICKERS` and `COLORS` dicts — the rest of the UI adapts automatically.
