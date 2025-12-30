# SeatPick Scraper

A Python scraper for extracting event listings from [SeatPick](https://seatpick.com/), a ticket comparison platform for sports events, concerts, and more.

## Features

- Scrape event listings from any SeatPick category page
- Handles pagination via "Load More" button automation
- Export to CSV format
- Comprehensive event data extraction including prices, venues, dates, and locations

## Installation

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

### Getting a ScrapingAnt API Key

This scraper uses the [ScrapingAnt API](https://scrapingant.com/) for JavaScript rendering and page automation.

1. Sign up for a free account at [https://app.scrapingant.com/signup](https://app.scrapingant.com/signup)
2. Get your API key from the dashboard
3. The free tier includes 10,000 API credits

**Note:** The free plan has a concurrency limit of 1 thread. For parallel scraping, consider upgrading to a paid plan.

### Setting the API Key

Set your ScrapingAnt API key as an environment variable:

```bash
export SCRAPINGANT_API_KEY="your_api_key_here"
```

Or pass it directly via command line:

```bash
python main.py --api-key "your_api_key_here"
```

## Usage

### Basic Usage

```bash
# Scrape English Premier League events (default)
python main.py

# Scrape to custom output file
python main.py --output seatpick_events.csv

# Load more pages (click Load More button multiple times)
python main.py --pages 5

# Scrape a different category
python main.py --url "https://seatpick.com/uefa-champions-league-tickets"

# Limit number of events
python main.py --limit 50

# Verbose logging
python main.py -v
```

### Command Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--output` | `-o` | Output CSV file path (default: events.csv) |
| `--api-key` | `-k` | ScrapingAnt API key |
| `--url` | `-u` | Category URL to scrape |
| `--pages` | `-p` | Number of times to click "Load More" (default: 2) |
| `--limit` | | Maximum number of events to scrape |
| `--verbose` | `-v` | Enable verbose logging |

## Output Fields

| Field | Description |
|-------|-------------|
| url | Event detail page URL |
| match_title | Event/match name (e.g., "Chelsea vs Arsenal") |
| date | Event date (e.g., "30 Dec 2025") |
| day_of_week | Day of the week (e.g., "Tuesday") |
| time | Event start time (e.g., "19:30") |
| venue | Venue name (e.g., "Stamford Bridge") |
| location | City and country (e.g., "London, United Kingdom") |
| price_from | Starting ticket price (e.g., "€84+") |
| event_id | Unique event identifier |
| category | Category name (e.g., "English Premier League") |
| date_scraped | Timestamp when data was scraped |

## Supported Categories

The scraper works with any SeatPick category page, including:

- **Football**: Premier League, Champions League, La Liga, Serie A, Bundesliga
- **Music**: Concerts, festivals, tours
- **Other Sports**: NBA, NFL, F1, Rugby
- **Cities**: Events by location

Simply provide the category URL with the `--url` parameter.

## Project Structure

```
SeatpickScraper/
├── main.py           # CLI entry point
├── scraper.py        # Main scraper class
├── models.py         # Event data model
├── utils.py          # Parsing utilities
├── config.py         # Configuration constants
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## How It Works

The scraper uses ScrapingAnt with JavaScript execution to:

1. Load the category page
2. Click the "Load More" button to reveal additional events
3. Parse all visible event cards from the DOM
4. Extract structured data using CSS selectors

Each "Load More" click reveals approximately 20 more events. The default setting (2 clicks) extracts around 60 events per category.

## Requirements

- Python 3.8+
- ScrapingAnt API key

## License

MIT License
