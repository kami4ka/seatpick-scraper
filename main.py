#!/usr/bin/env python3
"""CLI entry point for SeatPick event scraper."""

import argparse
import csv
import logging
import sys

from config import SCRAPINGANT_API_KEY, BASE_URL, DEFAULT_LOAD_MORE_CLICKS
from scraper import SeatpickScraper
from models import Event


def setup_logging(verbose: bool = False):
    """Configure logging.

    Args:
        verbose: Enable verbose (DEBUG) logging
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def export_to_csv(events: list, output_path: str):
    """Export events to CSV file.

    Args:
        events: List of Event objects
        output_path: Path to output CSV file
    """
    if not events:
        logging.warning("No events to export")
        return

    fieldnames = Event.field_names()

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for event in events:
            writer.writerow(event.to_dict())

    logging.info(f"Exported {len(events)} events to {output_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Scrape event listings from SeatPick ticket comparison site"
    )
    parser.add_argument(
        "--output",
        "-o",
        default="events.csv",
        help="Output CSV file path (default: events.csv)",
    )
    parser.add_argument(
        "--api-key",
        "-k",
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )
    parser.add_argument(
        "--url",
        "-u",
        default=f"{BASE_URL}/english-premier-league-tickets",
        help="Category URL to scrape (default: English Premier League)",
    )
    parser.add_argument(
        "--pages",
        "-p",
        type=int,
        default=DEFAULT_LOAD_MORE_CLICKS,
        help=f"Number of times to click 'Load More' (default: {DEFAULT_LOAD_MORE_CLICKS})",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Maximum number of events to scrape",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging",
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.verbose)

    # Get API key
    api_key = args.api_key or SCRAPINGANT_API_KEY

    if not api_key:
        logging.error("ScrapingAnt API key is required")
        logging.error("Set SCRAPINGANT_API_KEY environment variable or use --api-key")
        sys.exit(1)

    # Create scraper and run
    scraper = SeatpickScraper(api_key)
    events = scraper.scrape(
        url=args.url,
        load_more_clicks=args.pages,
        limit=args.limit,
    )

    if not events:
        logging.warning("No events found")
        sys.exit(0)

    # Export to CSV
    export_to_csv(events, args.output)

    print(f"\nSuccessfully scraped {len(events)} events to {args.output}")


if __name__ == "__main__":
    main()
