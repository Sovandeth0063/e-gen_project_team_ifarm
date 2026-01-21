import sqlite3
import os
from tabulate import tabulate
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'sheep_sorting_data.db')

def fetch_events(query, params=()):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    return rows

def view_today():
    today = datetime.now().date()
    query = '''SELECT timestamp, track_id, class_id, class_name, bbox_x, bbox_y, bbox_w, bbox_h, confidence, center_x, center_y, door_action FROM sheep_events WHERE date(timestamp) = ? ORDER BY timestamp DESC'''
    return fetch_events(query, (today.isoformat(),))

def view_last_7_days():
    since = (datetime.now() - timedelta(days=7)).date()
    query = '''SELECT timestamp, track_id, class_id, class_name, bbox_x, bbox_y, bbox_w, bbox_h, confidence, center_x, center_y, door_action FROM sheep_events WHERE date(timestamp) >= ? ORDER BY timestamp DESC'''
    return fetch_events(query, (since.isoformat(),))

def view_ytd():
    ytd = datetime(datetime.now().year, 1, 1).date()
    query = '''SELECT timestamp, track_id, class_id, class_name, bbox_x, bbox_y, bbox_w, bbox_h, confidence, center_x, center_y, door_action FROM sheep_events WHERE date(timestamp) >= ? ORDER BY timestamp DESC'''
    return fetch_events(query, (ytd.isoformat(),))

def clear_older_than_30_days():
    cutoff = (datetime.now() - timedelta(days=30)).date()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM sheep_events WHERE date(timestamp) < ?', (cutoff.isoformat(),))
    deleted = c.rowcount
    conn.commit()
    conn.close()
    return deleted

def print_table(events):
    headers = [
        'Timestamp', 'Track ID', 'Class ID', 'Class Name',
        'BBox X', 'BBox Y', 'BBox W', 'BBox H',
        'Confidence', 'Center X', 'Center Y', 'Door Action'
    ]
    if events:
        print(tabulate(events, headers=headers, tablefmt='fancy_grid'))
    else:
        print('No sheep events found for this selection.')

def main():
    while True:
        print("\nSheep Sorting Database Viewer")
        print("1. View today's table")
        print("2. View last 7 days")
        print("3. View year-to-date (YTD)")
        print("4. Clear records older than 30 days")
        print("5. Exit")
        choice = input("Select an option (1-5): ").strip()
        if choice == '1':
            print("\n--- Today's Events ---")
            print_table(view_today())
        elif choice == '2':
            print("\n--- Last 7 Days Events ---")
            print_table(view_last_7_days())
        elif choice == '3':
            print("\n--- Year-to-Date Events ---")
            print_table(view_ytd())
        elif choice == '4':
            deleted = clear_older_than_30_days()
            print(f"\nDeleted {deleted} records older than 30 days.")
        elif choice == '5':
            print("Exiting.")
            break
        else:
            print("Invalid selection. Please try again.")

if __name__ == '__main__':
    main()
