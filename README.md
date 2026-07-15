# Under-Eye Puffiness Tracker

A single-file web app for tracking under-eye puffiness against daily habits.
Open `index.html` in any browser (works great on a phone) — no install, no
account, no server. All data is stored privately in the browser via IndexedDB.

## What it tracks

Each daily entry records:

- **Photo** — taken with the phone camera or chosen from the gallery
  (automatically downscaled to save space)
- **Puffiness score** — 0 (none) to 10 (worst)
- **Minoxidil** — none / morning / night / both
- **Other products** — retinol, niacinamide, caffeine cream, vitamin C,
  hyaluronic acid, plus free-text extras
- **Alcohol** — none / 1–2 drinks / 3+ drinks
- **Sleep** — hours
- **Mood at bedtime** — stressed / meh / calm / great
- **Notes** — free text

## Screens

- **Log** — the daily entry form; picking a date loads that day's entry for editing
- **Calendar** — month view with photo thumbnails and the puffiness score on
  each logged day; tap a day to view, edit, or delete it
- **Trends** — puffiness line chart (14/30/90 days or all), average puffiness
  on days *with* vs *without* each habit, and a full data table
- **Data** — export a JSON backup (photos included) and import it on another
  device or browser

## Notes

- Data lives only in the browser it was entered in — use **Data → Export** for
  backups or to move between devices.
- Comparisons in Trends need at least 2 days on each side of a habit before
  they appear, and show correlation, not causation.
