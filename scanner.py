"""
Background loop. Every SCAN_INTERVAL_SECONDS, it re-runs every active
saved search against Craigslist, upserts any new listings into the DB,
and fires a notification the first time a listing matches a search.
"""
import time
import threading
import traceback

import db
import scraper
import matcher
import notifier

SCAN_INTERVAL_SECONDS = 120  # tune this down for faster alerts, up to be polite to Craigslist


def scan_once():
    searches = db.get_saved_searches(active_only=True)
    if not searches:
        return {"searches_run": 0, "new_matches": 0}

    new_matches = 0
    for s in searches:
        try:
            listings = scraper.fetch_listings(
                city=s["city"],
                query=s["keywords"].split(",")[0].strip() if s["keywords"] else "",
                min_price=s["min_price"],
                max_price=s["max_price"],
            )
        except Exception:
            print(f"[scanner] fetch failed for search '{s['name']}':")
            traceback.print_exc()
            continue

        for listing in listings:
            if not matcher.listing_matches(listing, s):
                continue

            listing_id, is_new = db.upsert_listing(
                url=listing["url"],
                title=listing["title"],
                price=listing["price"],
                location=listing["location"],
                image_url=listing["image_url"],
                posted_at=listing["posted_at"],
            )

            if db.already_alerted(s["id"], listing_id):
                continue

            notifier.notify(s["name"], listing)
            db.record_alert(s["id"], listing_id)
            new_matches += 1

    return {"searches_run": len(searches), "new_matches": new_matches}


def _loop():
    while True:
        try:
            result = scan_once()
            print(f"[scanner] ran {result['searches_run']} searches, "
                  f"{result['new_matches']} new matches")
        except Exception:
            print("[scanner] scan loop error:")
            traceback.print_exc()
        time.sleep(SCAN_INTERVAL_SECONDS)


def start_background_scanner():
    t = threading.Thread(target=_loop, daemon=True)
    t.start()
    return t
