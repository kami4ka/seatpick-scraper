"""Data models for SeatPick scraper."""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List


@dataclass
class Event:
    """Represents a single event/match listing from SeatPick."""

    url: str
    match_title: str
    date: str  # Format: "30 Dec 2025"
    day_of_week: str  # e.g., "Tuesday"
    time: str  # e.g., "19:30"
    venue: str  # e.g., "Stamford Bridge"
    location: str  # e.g., "London, United Kingdom"
    price_from: str  # e.g., "€84+"
    event_id: Optional[str] = None  # Extracted from URL
    category: Optional[str] = None  # e.g., "English Premier League"
    date_scraped: str = ""

    def __post_init__(self):
        """Set scrape timestamp and extract event ID."""
        if not self.date_scraped:
            self.date_scraped = datetime.now().isoformat()

        # Extract event ID from URL
        if self.url and "/event/" in self.url:
            self.event_id = self.url.split("/event/")[-1]

    def to_dict(self) -> dict:
        """Convert to dictionary for CSV export."""
        return asdict(self)

    @staticmethod
    def field_names() -> List[str]:
        """Return list of field names for CSV header."""
        return [
            "url",
            "match_title",
            "date",
            "day_of_week",
            "time",
            "venue",
            "location",
            "price_from",
            "event_id",
            "category",
            "date_scraped",
        ]
