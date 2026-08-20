"""
RBI Repo Rate Scraper
----------------------
Scrapes the current Policy Repo Rate (and related policy rates) from the
official RBI website (https://www.rbi.org.in) and appends the result to
a clean CSV file, building up a historical log every time it is run.

RBI does not publish a dedicated JSON/CSV API for the repo rate. The most
reliable, official, up-to-date source is the "Current Rates" panel shown
on the RBI homepage, which is updated live. This script parses that panel.

Usage:
    python rbi_repo_rate_scraper.py

Output:
    rbi_repo_rate.csv  (created if it doesn't exist, appended to otherwise)

Requirements:
    pip install requests beautifulsoup4 --break-system-packages
"""

import csv
import os
import re
import sys
from datetime import datetime

import requests
from bs4 import BeautifulSoup

RBI_HOME_URL = "https://www.rbi.org.in/Home.aspx"
CSV_FILE = "rbi_repo_rate.csv"

HEADERS = {
    # A realistic User-Agent avoids some basic bot-blocking.
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# Rate labels we care about, in the order we want them in the CSV.
# Keys are the exact (or near-exact) labels as they appear on the RBI page.
TARGET_RATES = [
    "Policy Repo Rate",
    "Standing Deposit Facility Rate",
    "Marginal Standing Facility Rate",
    "Bank Rate",
    "Fixed Reverse Repo Rate",
]


def fetch_page(url: str) -> str:
    """Download the RBI homepage HTML."""
    response = requests.get(url, headers=HEADERS, timeout=20)
    response.raise_for_status()
    return response.text


def parse_policy_rates(html: str) -> dict:
    """
    Parse the 'Policy Rates' table from the RBI homepage HTML.

    The RBI site renders each rate as a small table row/definition pair,
    e.g.:  Policy Repo Rate : 5.25%
    We search all table rows on the page and pick out the ones whose
    label matches our TARGET_RATES list, rather than relying on brittle
    CSS classes/ids that RBI can (and does) change.
    """
    soup = BeautifulSoup(html, "html.parser")
    rates = {}

    # RBI renders the rates panel as HTML tables with two cells per row:
    # label cell and value cell (value often contains a leading ':').
    for row in soup.find_all("tr"):
        cells = row.find_all(["td", "th"])
        if len(cells) < 2:
            continue

        label = cells[0].get_text(strip=True)
        value = cells[1].get_text(strip=True)

        # Clean up value: strip leading colon and whitespace, keep the %.
        value = value.lstrip(":").strip()

        for target in TARGET_RATES:
            if target.lower() == label.lower():
                rates[target] = value

    return rates


def extract_numeric_percent(value: str):
    """Extract the numeric portion of a value like '5.25%' -> 5.25 (float)."""
    match = re.search(r"[\d.]+", value)
    return float(match.group()) if match else None


def write_to_csv(rates: dict, csv_path: str = CSV_FILE) -> None:
    """
    Append a timestamped row of rates to the CSV file.
    Creates the file with a header row if it doesn't already exist.
    """
    file_exists = os.path.isfile(csv_path)

    fieldnames = ["date", "time_scraped"] + TARGET_RATES + [
        f"{r} (numeric %)" for r in TARGET_RATES
    ]

    now = datetime.now()
    row = {
        "date": now.strftime("%Y-%m-%d"),
        "time_scraped": now.strftime("%H:%M:%S"),
    }
    for rate_name in TARGET_RATES:
        raw_value = rates.get(rate_name, "N/A")
        row[rate_name] = raw_value
        numeric = extract_numeric_percent(raw_value) if raw_value != "N/A" else None
        row[f"{rate_name} (numeric %)"] = numeric if numeric is not None else "N/A"

    with open(csv_path, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def main():
    print(f"Fetching RBI homepage: {RBI_HOME_URL}")
    try:
        html = fetch_page(RBI_HOME_URL)
    except requests.RequestException as exc:
        print(f"ERROR: Could not fetch RBI page -> {exc}", file=sys.stderr)
        sys.exit(1)

    rates = parse_policy_rates(html)

    if "Policy Repo Rate" not in rates:
        print(
            "WARNING: Could not find 'Policy Repo Rate' on the page. "
            "RBI may have changed their page layout — inspect the HTML "
            "and update parse_policy_rates() accordingly.",
            file=sys.stderr,
        )
        sys.exit(2)

    print("Scraped rates:")
    for name in TARGET_RATES:
        print(f"  {name:35s}: {rates.get(name, 'N/A')}")

    write_to_csv(rates)
    print(f"\nSaved to '{CSV_FILE}' successfully.")


if __name__ == "__main__":
    main()