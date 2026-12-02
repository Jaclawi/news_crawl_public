# Import libraries
from bs4 import BeautifulSoup
import requests
import pandas as pd
from urllib.parse import urlsplit

# Define function to scrape teaser articles
def scrape_teaser_article(
    n_articles,
    main_page_to_scrape_url,
    landing_page_to_scrape_url,
    session,
    existing_article_urls=None,
):
    """
    Docstring for scrape_teaser_article function that scrapes a main landing page for its 
    teasers and searches with the teaser info the main article to scrape that too.
    
    Args:
        n_articles (integer or "all"): number of articles to scrape, either an integer or "all"
        main_page_to_scrape_url (string): URL of the main page to scrape
        landing_page_to_scrape_url (string): URL of the landing page to scrape
        session (requests.Session): A requests session to use for requests
        existing_article_urls (set, optional): A set of article URLs that have already been scraped

    Returns:
        results_df (dataframe): dataframe with scraped article details
    """
    scraped_article_urls = set()

    # Scrape the landing pages to find the nav items
    landing_page_to_scrape_request = session.get(landing_page_to_scrape_url)

    # Parse the content with BeautifulSoup
    soup_landing_page = BeautifulSoup(landing_page_to_scrape_request.content, "lxml")

    # Search for nav items
    nav_items = soup_landing_page.find_all("li", class_=["subnav__list-item", "nav-group__item"])

    # Create an empty list to store all nav item hrefs
    nav_items_href_list = []

    # Search for hrefs inside the nav items
    for nav_item in nav_items:
        # Find the <a> tag inside the <li> element (matches elements with these classes plus any additional ones)
        nav_item_a = nav_item.find("a", class_=["nav-item", "js-nav-item"])
        if not nav_item_a:
            continue
        nav_item_href = nav_item_a.get("href")
        
        # Skip placeholder links (like expandable menus with href="#")
        if not nav_item_href or nav_item_href == "#":
            continue
        
        # Append the href to the list
        nav_items_href_list.append(nav_item_href)

    # Initialize results list
    results = []
    
    # Track total articles scraped across all sections
    total_scraped = 0

    print("--scraper.py main function, scraping nav-items with href:--")
    # Loop over the nav items and extract the href to get to the individual subpages and scrape those
    for nav_href in nav_items_href_list:
        
        # Stop if we've reached the limit
        if n_articles != "all" and total_scraped >= n_articles:
            break

        # Add print statement to understand which hrefs the scraper function scrapes
        print(main_page_to_scrape_url+nav_href)
        subpage_to_scrape_request = session.get(main_page_to_scrape_url+nav_href)
        
        # Parse the content with BeautifulSoup
        soup_subpage = BeautifulSoup(subpage_to_scrape_request.content, "lxml")
        
        # Find all teaser items
        teasers = soup_subpage.find_all("li", class_="collection__teaser-item js-teaser-item")

        # Loop through each teaser and scrape the article
        for teaser in teasers:
            
            # Stop if we've reached the limit
            if n_articles != "all" and total_scraped >= n_articles:
                break
            
            # Skip live ticker teasers and articles (only want standard articles)
            if teaser.find("div", class_="teaser__liveticker"):
                continue

            # Extract teaser details
            teaser_kicker = teaser.find("span", class_="teaser__kicker-text")
            teaser_title = teaser.find("span", class_="teaser__title")
            teaser_lead = teaser.find("p", class_="teaser__lead")
            teaser_a = teaser.find("a")
            teaser_href = teaser_a.get("href")

            # Construct full article URL and request the article page
            if teaser_href.startswith("http"):
                article_url = teaser_href
            else:
                article_url = main_page_to_scrape_url + teaser_href

            # Skip the article if it has already been scraped or exists in the provided set of existing article URLs
            if (
                existing_article_urls is not None
                and article_url in existing_article_urls
            ) or article_url in scraped_article_urls:
                continue

            # Skip certain articles based on their URL path
            article_path = urlsplit(article_url).path.rstrip("/")
            if (
                article_path == "/play/tv/popupvideoplayer"
                or article_path.startswith("/article/file/")
                or article_path == "/kultur/ansichten/autorinnenportraet-milena-moser"
            ):
                continue

            article_to_scrape = session.get(article_url)

            # Parse the article content with BeautifulSoup
            article_soup = BeautifulSoup(article_to_scrape.content, "lxml")

            # Extract article header
            article_header = article_soup.find("span", class_="article-title__overline")

            # Extract article author
            article_author = article_soup.find("p", class_="article-author__name")

            # Extract publication date and time
            article_time = article_soup.find("p", class_="article-author__date")
            
            # Extract article text paragraphs
            article_texts = article_soup.find_all("p", class_="article-paragraph")
            string = ""

            # Concatenate all paragraph texts into a single string
            for article_text in article_texts:
                article_text_stripped = article_text.get_text(strip=True)
                string += article_text_stripped + " "
            article_text = string

            # Append the extracted details to the results list
            results.append(
            {
                "teaser_kicker": teaser_kicker.get_text(strip=True) if teaser_kicker else "",
                "teaser_title": teaser_title.get_text(strip=True) if teaser_title else "",
                "teaser_lead": teaser_lead.get_text(strip=True) if teaser_lead else "",
                "teaser_href": teaser_href,
                "article_url": article_url,
                "article_header": article_header.get_text(strip=True) if article_header else "",
                "article_time": article_time.get("data-publicationdate") if article_time else "",
                "article_author": article_author.get_text(strip=True) if article_author else "",
                "article_text": article_text
            }
        )

            scraped_article_urls.add(article_url)
            
            # Increment the counter
            total_scraped += 1

    # Transform the results dictionary into a dataframe
    results_df = pd.DataFrame(
        results,
        columns=[
            "teaser_kicker",
            "teaser_title",
            "teaser_lead",
            "teaser_href",
            "article_url",
            "article_header",
            "article_time",
            "article_author",
            "article_text",
        ],
    )

    return results_df 

if __name__ == "__main__":
    import cProfile
    import pstats

    print("Start scraping")
    print("----------------------------------------------------------------")

    # Start scraping whilst profiling the runtime and save the results as a df
    with requests.Session() as session:
        with cProfile.Profile() as pr:
            results_df = scrape_teaser_article(
                n_articles="all",
                main_page_to_scrape_url="https://www.srf.ch",
                landing_page_to_scrape_url="https://www.srf.ch/news",
                session=session,
            )
    stats = pstats.Stats(pr)
    stats.sort_stats(pstats.SortKey.TIME)
    stats.print_stats()
    
    # Save the timing report as a csv
    stats_data = []
    for key, value in stats.stats.items():
        filename, lineno, function = key
        ncalls, tottime, cumtime, callers = value[0], value[2], value[3], value[4]
        stats_data.append({
            'filename': filename,
            'lineno': lineno,
            'function': function,
            'ncalls': ncalls,
            'tottime': tottime,
            'cumtime': cumtime
        })
    stats_df = pd.DataFrame(stats_data)
    stats_df = stats_df.sort_values('tottime', ascending=False)
    stats_df.to_csv("output/logs/runtime_stats.csv", sep=",", index=False)


    print("Scraping complete")
    print("----------------------------------------------------------------")

    # Save the dataframe as a csv
    results_df.to_csv("output/testing/results_srf_interim.csv", sep = ",", index=False)
    print(results_df.head())

    print("----------------------------------------------------------------")
    print("Data saved as csv")
