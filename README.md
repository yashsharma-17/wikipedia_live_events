# Wikipedia Live Events

This application has 3 parts:
## Data Ingestion:
This part connects with the wikipedia live events URL and fetch the events from it.

## Data Processing:
This part connects to a duckdb database, creates a 'wikipedia_events' table and stores the live events into it in batches of 50 events.

## Data Analysis:
This part provides the analysis on the data stored in the 'wikipedia_events' table. It provides insights for the following:

- What's the average edit size by wiki type?
- Which wikis (language versions) have the highest activity?
