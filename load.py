# Import libraries
import pandas as pd
from sqlalchemy import create_engine
import sqlite3
import datetime as dt

# Define function to get recent article URLs from the database
def get_recent_article_urls(database_name, limit=700):
    """Return article URLs from the most recently inserted database rows."""
    
    # Connect to database
    connection = sqlite3.connect(database_name)

    # Query the database for the most recent article URLs
    try:
        rows = connection.execute(
            "SELECT article_url FROM scraper ORDER BY rowid DESC LIMIT ?",
            (limit,),
        ).fetchall()
    finally:
        connection.close()

    # Return a set of article URLs, filtering out any None values
    return {row[0] for row in rows if row[0]}

# Define function to load scraped/extracted data into database
def load(results_df_cleaned, database_name):
    """
    Docstring for load function which takes the cleaned dataframe and loads it into the matching columns within the database
    
    Args:
        results_df_cleaned (dataframe): A dataframe containing the same columns as in the table within the database

    Returns:
        len(results_df_cleaned) (int) : Returns the amount of articles newly added to the database
    """
    # Create the engine to connect to the database
    engine = create_engine("sqlite:///" + database_name, echo = False)

    # Get existing article_urls from the database to avoid duplicates
    existing_urls = pd.read_sql("SELECT article_url FROM scraper", con = engine)
    
    # Filter out rows from the dataframe to be inserted that already exist in the database
    results_df_cleaned = results_df_cleaned[~results_df_cleaned['article_url'].isin(existing_urls['article_url'])]
    print(f"Filtered out {len(existing_urls)} existing articles. Inserting {len(results_df_cleaned)} new articles.")
    
    # Feed the results_df_cleaned to the database based on matching columns
    if len(results_df_cleaned) > 0:
        results_df_cleaned = results_df_cleaned.copy()
        results_df_cleaned["scrape_date"] = dt.date.today().isoformat()
        results_df_cleaned.to_sql("scraper", con = engine, if_exists = "append", index = False)
    else:
        print("No new articles to insert.")

    # Returns the amount of new articles added to the database
    return len(results_df_cleaned)

if __name__ == "__main__":
    
    print("Start loading")
    print("----------------------------------------------------------------")
    
    # Import interim scraped csv file and transform it as a df
    df = pd.read_csv("output/testing/results_srf_cleaned.csv")
    
    # Use the load function to feed it into the dataframe
    load(df, "scraper_test.db")

    print("Loading complete")
    print("----------------------------------------------------------------")
    
    print("Start test query")
    print("----------------------------------------------------------------")
    # Create a connection to the sqlite database
    con = sqlite3.connect("scraper_test.db")

    # Create a database cursor
    cur = con.cursor()

    # Test query to get article urls from the database using function
    recent_urls = get_recent_article_urls("scraper_test.db", limit=5)
    print("Recent article URLs:")
    for url in recent_urls:
        print(url)

    # Close the connection to commit to the database
    con.commit()

    print("----------------------------------------------------------------")
    print("Test query complete")