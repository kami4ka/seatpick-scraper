"""Configuration constants for SeatPick scraper."""

import os

# ScrapingAnt API configuration
SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"
SCRAPINGANT_API_KEY = os.environ.get("SCRAPINGANT_API_KEY", "")

# Target URLs
BASE_URL = "https://seatpick.com"
DEFAULT_CATEGORY_URL = f"{BASE_URL}/english-premier-league-tickets"

# JavaScript snippet to load multiple pages (clicks "Load More" until target reached)
# This runs in the browser context via ScrapingAnt
JS_LOAD_MORE_EVENTS = """
async function loadMoreEvents(targetClicks) {
    const delay = ms => new Promise(r => setTimeout(r, ms));

    // Wait for initial content to load
    await delay(2000);

    let clicks = 0;
    while (clicks < targetClicks) {
        // Scroll to bottom to ensure button is visible
        window.scrollTo(0, document.body.scrollHeight);
        await delay(500);

        // Find the Load More button
        const loadMoreBtn = Array.from(document.querySelectorAll('button')).find(b =>
            b.innerText.trim().toLowerCase() === 'load more'
        );

        if (!loadMoreBtn || loadMoreBtn.disabled || loadMoreBtn.offsetParent === null) break;

        // Scroll button into view and click
        loadMoreBtn.scrollIntoView({ behavior: 'instant', block: 'center' });
        await delay(300);
        loadMoreBtn.click();

        // Wait for new content to load
        await delay(2000);
        clicks++;
    }

    await delay(1000);
    return document.documentElement.outerHTML;
}
await loadMoreEvents(%d);
"""

# CSS selectors for event extraction
SELECTORS = {
    "event_item": "div[class*='LisItem']",
    "event_link": "a[href*='-tickets/event/']",
}

# Request settings
REQUEST_TIMEOUT = 120  # seconds (longer timeout for JS execution)
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds
DEFAULT_LOAD_MORE_CLICKS = 2  # Number of times to click "Load More" by default
