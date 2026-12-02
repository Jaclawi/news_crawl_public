# Import libraries
import pandas as pd

def transform(results_df):
    """
    Docstring for transform function that cleans and transforms the scraped dataframe
    
    Args:
        results_df (dataframe): A uncleaned dataframe containing the same columns as in the table within the database

    Returns:
        results_df_cleaned (dataframe): A dataframe with cleaned strings containing the same columns and dimension
    """
    # Transform results to a dataframe
    results_df = pd.DataFrame(results_df)

    # Delete duplicate rows using columns "article_url"
    results_df = results_df.drop_duplicates(subset=["article_url"])

    # Delete weird invisible character in the middle of some "article_text"
    results_df_cleaned = results_df.replace({"article_text": {" ": ""}}, regex = True)

    # Delete empty space at the end of the string in "article_text"
    results_df_cleaned["article_text"] = results_df_cleaned["article_text"].str.rstrip()

    # Delete asterix created by strange string imports in "teaser_lead"
    # NOT IMPLEMENTED, apparently pandas read_csv already handles this well

    # Delete "Autor" in "article_author"
    results_df_cleaned = results_df_cleaned.replace({"article_author":{"Autor:": ""}}, regex = True)

    # Change date format in "article_time" to YYYY-MM-DD HH:MM:SS
    results_df_cleaned["article_time"] = pd.to_datetime(results_df_cleaned["article_time"], errors = "coerce", utc=True).dt.strftime("%Y-%m-%d %H:%M:%S")

    return results_df_cleaned

if __name__ == "__main__":
    
    print("Start transformation")
    print("----------------------------------------------------------------")
    
    # Import interim scraped csv file
    df = pd.read_csv("output/testing/results_srf.csv")

    # Perform transformations
    df_transformed = transform(df)

    print("Transformation complete")
    print("----------------------------------------------------------------")
    
    # Save the cleaned dataframe as a csv
    df_transformed.to_csv("output/testing/results_srf_cleaned.csv", sep = ",", index=False)
    
    print("File saved")