import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import schedule
import time
import yaml
from datetime import datetime

from database import initialize_db
from hunter import fetch
from classifier import filter
from extractor import parse
from notifier import send

def load_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def run_pipeline():
    print("\n" + "="*50)
    print(f"Pipeline started: {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
    print("="*50)

    try:
        # Step 1 — Hunt
        raw_results = fetch()
        if not raw_results:
            print("Hunter returned no results. Ending run.")
            return

        # Step 2 — Classify
        classified_leads = filter(raw_results)
        if not classified_leads:
            print("Classifier found no leads. Ending run.")
            return

        # Step 3 — Extract
        extracted_leads = parse(classified_leads)
        if not extracted_leads:
            print("All leads were duplicates. Ending run.")
            return

        # Step 4 — Notify
        send(extracted_leads)

        print(f"\nPipeline complete. {len(extracted_leads)} new leads sent.")

    except Exception as e:
        print(f"Pipeline error: {e}")

    print("="*50)

def start_scheduler():
    config = load_config()
    times = config['schedule']['times']

    for t in times:
        schedule.every().day.at(t).do(run_pipeline)
        print(f"Scheduled run at {t}")

    print("\nScheduler running. Press Ctrl+C to stop.")
    print("To run immediately once, type: python3 src/main.py --now\n")

    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    # Initialize database on startup
    initialize_db()

    # Run immediately if --now flag passed
    if len(sys.argv) > 1 and sys.argv[1] == '--now':
        print("Running pipeline immediately...")
        run_pipeline()
    else:
        start_scheduler()