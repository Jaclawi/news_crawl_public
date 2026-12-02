# Import libraries and custom functions
from scraper import scrape_teaser_article
from load import get_recent_article_urls, load
from transform import transform
import datetime as dt
from scheduler import Scheduler
import csv
import time
import sqlite3
import os
import requests
from multiprocessing import Pool

# Define function for applying extracting, transforming and loading
def extract_transform_load(database_name, landing_page, existing_article_urls=None):
    """
    Docstring for extract_transform_load function which is essentially the coordination function for the ETL process

    Args:
        database_name (string): A string for the database name to which store data into it
    
    Returns:
        -
    """
    # Get the ETL start time for logging purposes
    etl_start = dt.datetime.now()

    # Create log file if it does not exist and add header if the file is empty
    log_path = "output/logs/log.csv"
    log_header = [
        "etl_start",
        "landing_page",
        "scrape_exe_time",
        "transform_exe_time",
        "n_articles",
        "load_exe_time",
        "etl_end",
        "wall"
    ]

    # Check if the log file exists and if it is empty, then create it and add the header
    if not os.path.exists(log_path) or os.path.getsize(log_path) == 0:
        with open(log_path, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(log_header)
    
    # Initiate empty list with fields for the log csv
    log_list = []
    
    # Append the ETL start time to the log list (this grabs the time value from outside the loop)
    log_list.append(etl_start)

    # Append the page currently scraped to the log list
    log_list.append(landing_page)

    print(f"Start scraping {landing_page} at {etl_start}")
    print("----------------------------------------------------------------")
    
    # Start scraping and deliver results as dataframe
    scrape_start = time.time()

    # Create a fresh session for each scrape run and close it afterwards
    session = requests.Session()
    session.headers.update({"Connection": "close"})
    try:
        results_df = scrape_teaser_article(
            n_articles="all",
            main_page_to_scrape_url="https://www.srf.ch",
            landing_page_to_scrape_url=landing_page,
            session=session,
            existing_article_urls=existing_article_urls,
        )
    finally:
        session.close()

    scrape_end = time.time()

    scrape_exe_time = scrape_end - scrape_start
    log_list.append(scrape_exe_time)
    print(f"Finished scraping {landing_page} at {scrape_end} in {scrape_exe_time}")
    print("----------------------------------------------------------------")

    # Clean the results and save it back as a dataframe
    transform_start = time.time()
    results_df_cleaned = transform(results_df)
    transform_end = time.time()
    
    transform_exe_time = transform_end - transform_start
    log_list.append(transform_exe_time)
    print(f"Finished cleaning {landing_page} in {transform_exe_time}")
    print("----------------------------------------------------------------")

    # Load the cleaned dataframe into the database and store the n_articles scraped and saved to the log list
    load_start = time.time()
    n_articles_added = load(results_df_cleaned, database_name)
    log_list.append(n_articles_added)
    load_end = time.time()

    load_exe_time = load_end - load_start
    log_list.append(load_exe_time)
    print(f"Finished loading -{n_articles_added} from {landing_page} in {load_exe_time}")
    print("----------------------------------------------------------------")

    # Get the ETL end time for logging purposes
    etl_end = dt.datetime.now()
    log_list.append(etl_end)

    # Calculate wall time
    wall = etl_end - etl_start
    log_list.append(wall)

    # Append the log data to the csv
    with open(log_path, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(log_list)

# Create the backup function
def backup(database, database_backup):
    """
    Docstring for backup function that enables database backup to another local drive
    
    Args:
        database (string): A string for path of the database to which store data into it
        database_backup (string): A string for path of the database to which store data into it
    
    Returns:
        -
    """
    
    print("Start daily backup")
    print("----------------------------------------------------------------")
    
    # Establish database connection
    con = sqlite3.connect(database)
    bck = sqlite3.connect(database_backup)

    # Use backup connector
    with bck:
            con.backup(bck, pages=1)
    bck.close()
    con.close()

    print("Finished daily backup")
    print("----------------------------------------------------------------")

def run_scrape_jobs():
    """
    Docstring for run_scrape_jobs function that runs the scraping jobs for all landing pages

    Args:
        -
    Returns:
        -
    """
    landing_pages = [
        "https://www.srf.ch/news",
        "https://www.srf.ch/kultur",
        "https://www.srf.ch/wissen",
    ]
    database_name = "scraper.db"
    existing_article_urls = get_recent_article_urls(database_name)
    with Pool(processes=3) as p:
        p.starmap(
            extract_transform_load,
            [
                (database_name, landing_page, existing_article_urls)
                for landing_page in landing_pages
            ],
        )

if __name__ == "__main__":

    print("Start daily scraping")
    print("----------------------------------------------------------------")
    
    # Prepare the scheduler object for scraping
    schedule_scraping = Scheduler()

    # Schedule the scraping job once a day
    schedule_scraping.daily(
        dt.time(hour=23, minute=10, second=0),
        run_scrape_jobs,
    )

    # Prepare the scheduler object for backup
    schedule_backup = Scheduler()

    # Create a scheduler that creates the job on a daily basis
    schedule_backup.daily(dt.time(hour = 18, minute=57, second=0), lambda: backup(database = "scraper.db",
                                                                database_backup = "~/daten/NewsDB/scraper_backup.db"))
    
    # Keep the program running to allow scheduled tasks to execute
    print("Scheduler is running. Press Ctrl+C to stop.")
    print("----------------------------------------------------------------")
    
    try:
        while True:
            schedule_scraping.exec_jobs()
            schedule_backup.exec_jobs()
            time.sleep(100)  # Sleep for a while to avoid busy waiting
    except KeyboardInterrupt:
        print("\n----------------------------------------------------------------")
        print("Scheduler stopped by user")
        print("----------------------------------------------------------------")
