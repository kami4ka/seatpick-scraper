"""Parsing utilities for SeatPick scraper."""

import re
import logging
from typing import List, Dict, Optional
from bs4 import BeautifulSoup

from config import BASE_URL, SELECTORS

logger = logging.getLogger(__name__)


def parse_event_item(item_div, category: Optional[str] = None) -> Optional[Dict]:
    """Parse a single event item div into event data.

    Args:
        item_div: BeautifulSoup element containing event data
        category: Category name (e.g., "English Premier League")

    Returns:
        Dictionary with event data or None if parsing fails
    """
    try:
        # Get the event link
        link = item_div.select_one("a[href*='-tickets/event/']")
        if not link:
            return None

        href = link.get("href", "")
        if not href:
            return None

        # Full URL
        url = href if href.startswith("http") else f"{BASE_URL}{href}"

        # Get all text content from the link (contains all event info)
        text = link.get_text(separator="\n", strip=True)
        lines = [line.strip() for line in text.split("\n") if line.strip()]

        if len(lines) < 4:
            logger.debug(f"Not enough lines in event item: {lines}")
            return None

        # Structure from ScrapingAnt output:
        # 0: 'Tuesday'
        # 1: '30 Dec'
        # 2: '2025'
        # 3: 'Burnley vs Newcastle United'
        # 4: '19:30'
        # 5: '・'
        # 6: 'Turf Moor'
        # 7: '$116'
        # 8: '+'
        # 9: '・'
        # 10: 'Burnley, United Kingdom'
        # 11: 'From $116'

        day_of_week = lines[0] if lines else ""
        day_month = lines[1] if len(lines) > 1 else ""
        year = lines[2] if len(lines) > 2 else ""
        match_title = lines[3] if len(lines) > 3 else ""

        # Combine date
        date = f"{day_month} {year}".strip()

        # Initialize with empty values
        time = ""
        venue = ""
        price_from = ""
        location = ""

        # Find time (pattern like "19:30")
        for i, line in enumerate(lines[4:], start=4):
            if re.match(r"^\d{1,2}:\d{2}$", line):
                time = line
                # Venue is typically 2 positions after time (skipping separator)
                if len(lines) > i + 2:
                    venue = lines[i + 2]
                break

        # Find price (pattern like "$116" or "€84")
        for i, line in enumerate(lines):
            price_match = re.match(r"^(€|£|\$)(\d+)$", line)
            if price_match:
                # Check if next line is "+"
                if len(lines) > i + 1 and lines[i + 1] == "+":
                    price_from = f"{price_match.group(1)}{price_match.group(2)}+"
                else:
                    price_from = f"{price_match.group(1)}{price_match.group(2)}"
                break

        # Find location (pattern like "City, Country")
        for line in lines:
            if "," in line and not line.startswith("From") and not re.match(r"^[\d€£$]", line):
                # Check if it looks like a location
                if re.search(r"[A-Z][a-z]+,\s*[A-Z]", line):
                    location = line
                    break

        return {
            "url": url,
            "match_title": match_title,
            "date": date,
            "day_of_week": day_of_week,
            "time": time,
            "venue": venue,
            "location": location,
            "price_from": price_from,
            "category": category,
        }

    except Exception as e:
        logger.warning(f"Failed to parse event item: {e}")
        return None


def parse_events(html: str, category: Optional[str] = None) -> List[Dict]:
    """Parse all events from HTML content.

    Args:
        html: HTML content of the page
        category: Category name for events

    Returns:
        List of event dictionaries
    """
    soup = BeautifulSoup(html, "lxml")
    events = []
    seen_urls = set()

    # Find all event items using the CSS selector
    event_items = soup.select(SELECTORS["event_item"])
    logger.debug(f"Found {len(event_items)} event items")

    for item in event_items:
        event_data = parse_event_item(item, category)
        if event_data and event_data["url"] not in seen_urls:
            seen_urls.add(event_data["url"])
            events.append(event_data)

    logger.info(f"Parsed {len(events)} unique events")
    return events


def extract_category_from_url(url: str) -> str:
    """Extract category name from URL.

    Args:
        url: URL like 'https://seatpick.com/english-premier-league-tickets'

    Returns:
        Category name like 'English Premier League'
    """
    # Extract path segment
    path = url.rstrip("/").split("/")[-1]

    # Remove '-tickets' suffix
    if path.endswith("-tickets"):
        path = path[:-8]

    # Convert to title case with spaces
    category = path.replace("-", " ").title()

    return category
