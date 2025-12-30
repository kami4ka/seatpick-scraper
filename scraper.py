"""Main scraper class for SeatPick."""

import base64
import logging
import time
from typing import List, Optional

import requests

from config import (
    SCRAPINGANT_API_URL,
    JS_LOAD_MORE_EVENTS,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY,
    DEFAULT_LOAD_MORE_CLICKS,
    BASE_URL,
)
from models import Event
from utils import parse_events, extract_category_from_url

logger = logging.getLogger(__name__)


class SeatpickScraper:
    """Scraper for SeatPick event listings."""

    def __init__(self, api_key: str):
        """Initialize scraper with API key.

        Args:
            api_key: ScrapingAnt API key
        """
        self.api_key = api_key
        self.session = requests.Session()

    def _build_js_snippet(self, load_more_clicks: int) -> str:
        """Build JavaScript snippet for loading more events.

        Args:
            load_more_clicks: Number of times to click Load More button

        Returns:
            Base64-encoded JavaScript snippet
        """
        js_code = JS_LOAD_MORE_EVENTS % load_more_clicks
        return base64.b64encode(js_code.encode()).decode()

    def fetch_page(self, url: str, load_more_clicks: int = 0) -> Optional[str]:
        """Fetch page HTML with JavaScript execution.

        Args:
            url: URL to fetch
            load_more_clicks: Number of times to click Load More

        Returns:
            HTML content or None on failure
        """
        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": "true",
        }

        # Add JS snippet if we need to click Load More
        if load_more_clicks > 0:
            params["js_snippet"] = self._build_js_snippet(load_more_clicks)
            # Increase wait time for JS execution
            params["wait_for_selector"] = "div[class*='LisItem']"

        for attempt in range(MAX_RETRIES):
            try:
                logger.info(
                    f"Fetching {url} (attempt {attempt + 1}/{MAX_RETRIES}, "
                    f"load_more_clicks={load_more_clicks})"
                )

                response = self.session.get(
                    SCRAPINGANT_API_URL,
                    params=params,
                    timeout=REQUEST_TIMEOUT,
                )

                if response.status_code == 200:
                    html = response.text
                    logger.info(f"Successfully fetched page ({len(html)} bytes)")
                    return html
                else:
                    logger.warning(
                        f"Request failed with status {response.status_code}: "
                        f"{response.text[:200]}"
                    )

            except requests.exceptions.Timeout:
                logger.warning(f"Request timed out (attempt {attempt + 1})")
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed: {e}")

            if attempt < MAX_RETRIES - 1:
                logger.info(f"Retrying in {RETRY_DELAY} seconds...")
                time.sleep(RETRY_DELAY)

        logger.error(f"Failed to fetch {url} after {MAX_RETRIES} attempts")
        return None

    def scrape(
        self,
        url: Optional[str] = None,
        load_more_clicks: int = DEFAULT_LOAD_MORE_CLICKS,
        limit: Optional[int] = None,
    ) -> List[Event]:
        """Scrape events from SeatPick.

        Args:
            url: URL to scrape (default: English Premier League)
            load_more_clicks: Number of times to click Load More button
            limit: Maximum number of events to return

        Returns:
            List of Event objects
        """
        if url is None:
            url = f"{BASE_URL}/english-premier-league-tickets"

        # Extract category from URL
        category = extract_category_from_url(url)
        logger.info(f"Scraping category: {category}")

        # Fetch page with JavaScript execution
        html = self.fetch_page(url, load_more_clicks=load_more_clicks)

        if not html:
            logger.error("Failed to fetch page content")
            return []

        # Parse events
        event_dicts = parse_events(html, category=category)

        if not event_dicts:
            logger.warning("No events found on page")
            return []

        # Convert to Event objects
        events = [Event(**data) for data in event_dicts]

        # Apply limit if specified
        if limit and len(events) > limit:
            events = events[:limit]

        logger.info(f"Scraped {len(events)} events")
        return events

    def scrape_multiple_categories(
        self,
        urls: List[str],
        load_more_clicks: int = DEFAULT_LOAD_MORE_CLICKS,
    ) -> List[Event]:
        """Scrape events from multiple category URLs.

        Args:
            urls: List of category URLs to scrape
            load_more_clicks: Number of times to click Load More per page

        Returns:
            Combined list of Event objects
        """
        all_events = []

        for url in urls:
            logger.info(f"Scraping: {url}")
            events = self.scrape(url=url, load_more_clicks=load_more_clicks)
            all_events.extend(events)

            # Brief delay between categories to be polite
            if url != urls[-1]:
                time.sleep(2)

        logger.info(f"Total events scraped: {len(all_events)}")
        return all_events
