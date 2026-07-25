# Agora

A minimal, runnable prototype of a marketplace alert tool:
create a saved search, and get notified the moment a matching Craigslist
listing goes live.

This targets **Craigslist**, not Facebook Marketplace. Facebook has no
public API for Marketplace and scraping it violates their Terms of
Service — that's the hard, risky part of building this out fully.
Craigslist is plain server-rendered HTML with no login wall, which makes
it the right place to validate the idea first.

## What's included

- `db.py` — SQLite storage (saved searches, seen listings, sent alerts)
- `scraper.py` — fetches & parses Craigslist search results
- `matcher.py` — include/exclude keyword + price range filtering
- `notifier.py` — console alerts, with optional Telegram push
- `scanner.py` — background loop that re-runs every active search on an interval
- `app.py` — Flask dashboard: add/pause/delete saved searches, view live alerts
- `templates/`, `static/` — the dashboard UI

## Setup

```bash
cd agora-mvp
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open **http://localhost:5050**.

The background scanner starts automatically and re-checks every active
saved search every 2 minutes (`SCAN_INTERVAL_SECONDS` in `scanner.py`).
You can also hit **"scan now"** in the dashboard to trigger an immediate
check without waiting.

## Adding a saved search

- **Craigslist city** is the subdomain from craigslist.org, e.g. `newyork`,
  `sfbay`, `losangeles`, `chicago`. Browse craigslist.org to find yours.
- **Keywords** — comma separated, matches if title contains *any* of them.
- **Exclude keywords** — comma separated, listing is skipped if title
  contains *any* of them.
- **Min / max price** — optional.

## Optional: push notifications via Telegram

By default alerts only show up in the dashboard (and print to the
console). To also get a phone notification the instant something
matches:

1. Message **@BotFather** on Telegram, send `/newbot`, follow the
   prompts — you'll get a bot token.
2. Send your new bot any message, then visit
   `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your chat id
   in the response JSON.
3. Copy `.env.example` to `.env` and fill in both values, then:
   ```bash
   export $(cat .env | xargs)
   python app.py
   ```

## Known limitations (this is an MVP, not production)

- **Craigslist markup changes periodically.** If `scan_once()` starts
  returning zero results, open a search results page in your browser,
  view source, and update the CSS selectors in `scraper.py`.
- **No Facebook Marketplace support yet.** Adding it means either
  reverse-engineering their internal GraphQL API (fragile, against ToS)
  or driving a real logged-in browser session with Playwright (slower,
  higher infra cost, still against ToS). Worth validating demand on
  Craigslist before taking on that risk.
- **Single process, single machine.** Fine for testing with yourself or
  a few friends. A real multi-user product needs per-user rate limiting,
  a proper job queue (e.g. Celery + Redis) instead of a thread loop, and
  IP rotation so Craigslist doesn't rate-limit or block your scanner.
- **No auth.** Anyone who can reach the dashboard can see/edit all
  searches. Fine for `localhost`, not fine to deploy publicly as-is.
- **SQLite** is fine for an MVP; move to Postgres before you have real
  concurrent users.

## Suggested next steps

1. Run it against a few real searches for a week, see if the alert speed
   actually helps you (or test users) win deals.
2. If yes: add user accounts + auth, move scan loop to a proper task
   queue, add a second marketplace (OfferUp has a friendlier API surface
   than Facebook).
3. If the core value is proven: only then invest in the harder Facebook
   Marketplace integration and a native mobile app with push notifications.
