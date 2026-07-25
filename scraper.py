"""
Craigslist scraper.

Craigslist search results are plain server-rendered HTML, no login or API
key needed, which is why this is the easiest marketplace to prototype
against. Structure occasionally changes -- if parsing starts returning
nothing, inspect a live search results page and adjust the CSS selectors
below.
"""
import re
import requests
from bs4 import BeautifulSoup

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def search_url(city, query, min_price=None, max_price=None):
    """Build a Craigslist search URL for the "for sale - all" category."""
    base = f"https://{city}.craigslist.org/search/sss"
    params = {"query": query, "sort": "date"}
    if min_price:
        params["min_price"] = min_price
    if max_price:
        params["max_price"] = max_price
    qs = "&".join(f"{k}={requests.utils.quote(str(v))}" for k, v in params.items())
    return f"{base}?{qs}"


def fetch_listings(city, query, min_price=None, max_price=None, timeout=15):
    """
    Fetch and parse one page of Craigslist search results.

    Returns a list of dicts: title, price, url, location, image_url, posted_at
    """
    url = search_url(city, query, min_price, max_price)
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    resp.raise_for_status()
    return parse_listings(resp.text)


def parse_listings(html):
    soup = BeautifulSoup(html, "html.parser")
    results = []

    # Craigslist has changed its markup a few times over the years.
    # This targets the current "li.cl-search-result" card layout, with a
    # fallback to the older "li.result-row" layout.
    cards = soup.select("li.cl-search-result") or soup.select("li.result-row")

    for card in cards:
        link_el = card.select_one("a.cl-app-anchor, a.result-title, a[href*='.html']")
        if not link_el or not link_el.get("href"):
            continue
        url = link_el["href"]

        title_el = card.select_one(".title, .result-title")
        title = title_el.get_text(strip=True) if title_el else link_el.get_text(strip=True)

        price_el = card.select_one(".price, .result-price")
        price = None
        if price_el:
            digits = re.sub(r"[^\d]", "", price_el.get_text())
            price = int(digits) if digits else None

        loc_el = card.select_one(".location, .result-hood")
        location = loc_el.get_text(strip=True).strip("()") if loc_el else None

        img_el = card.select_one("img")
        image_url = img_el.get("src") if img_el else None

        time_el = card.select_one("time")
        posted_at = time_el.get("datetime") if time_el else None

        results.append({
            "title": title,
            "price": price,
            "url": url,
            "location": location,
            "image_url": image_url,
            "posted_at": posted_at,
        })

    return results
