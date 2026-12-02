## PROJECT CURRENTLY GATHERING DATA....

So far **3056** articles have been scraped.

## **Introduction**
This repo contains all files and reports for my project on scraping, performing EDA and diving deeper into llm's all with set scraped SRF articles.

The project is seperated into 2 parts.
1. Data gathering and web scraping
2. Explorative data analysis on scraped dataset
3. Deeper data analysis focusing on Natural language processing and LLM's (to be done)


 
It is heavily inspired by an awesome video by David Kriesel, go check it out!  
https://www.youtube.com/watch?v=-YpwsdRKt8Q

Furthermore the following papers have further inspired the analysis:  
*ROBBIE: Robust Bias Evaluation of Large Generative Language Models*  
https://arxiv.org/abs/2311.18140

*When Neutral Summaries are not that Neutral: Quantifying Political Neutrality in LLM-Generated News Summaries*  
https://arxiv.org/abs/2410.09978


**All analysis are only out of personal interest.  
No data collected gets shared or sold.**

![](assets/project_sketch.png)


## **Part 1, Data gathering**

The entire pipeline is orchestrated by `main.py` that contains a scheduler which once a day activates the ETL process consisting of files `scraper.py`, `load.py` and `transform.py`.

It is run on a raspberry pi and optionally i would have used docker but my raspberry is to old to support docker architecture. Thus main.py is simply run as a daemon.



## **Part 2 and 3, Data Analysis**

To be done...

I wanna dive into Natural language processing and also work with current LLM's and critically compare some of them!