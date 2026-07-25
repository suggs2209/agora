"""Filter listings against a saved search's include/exclude/price rules."""


def _split_keywords(raw):
    if not raw:
        return []
    return [k.strip().lower() for k in raw.split(",") if k.strip()]


def listing_matches(listing, saved_search):
    """True if `listing` satisfies `saved_search`'s filters."""
    title = (listing.get("title") or "").lower()

    include_kw = _split_keywords(saved_search.get("keywords"))
    exclude_kw = _split_keywords(saved_search.get("exclude_keywords"))

    # ANY include keyword present (if none set, everything passes this check)
    if include_kw and not any(k in title for k in include_kw):
        return False

    # NO exclude keyword may be present
    if exclude_kw and any(k in title for k in exclude_kw):
        return False

    price = listing.get("price")
    min_price = saved_search.get("min_price")
    max_price = saved_search.get("max_price")

    if min_price is not None and price is not None and price < min_price:
        return False
    if max_price is not None and price is not None and price > max_price:
        return False

    return True
