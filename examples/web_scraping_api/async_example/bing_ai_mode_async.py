import json
import os
import time

from decodo import (
    BingAiModeParams,
    DecodoClient,
    DecodoConfig,
    Target,
    WebScrapingApiConfig,
)

api_key = os.environ["DECODO_API_KEY"]

client = DecodoClient(
    DecodoConfig(
        web_scraping_api=WebScrapingApiConfig(api_key=api_key),
    )
)

task = client.web_scraping_api.scrape_async(
    BingAiModeParams(
        target=Target.BingAiMode,
        prompt='What are the top three dog breeds?',
        parse=True,
        geo='United States',
    )
)

status = task['status']

while status == 'pending':
    print('Polling for results...')
    time.sleep(3)
    status = client.web_scraping_api.get_status(task['id'])['status']

if status != 'done':
    raise RuntimeError(f"Task {task['id']} ended with status {status!r}.")

results = client.web_scraping_api.get_results(task['id'])

if results:
    print(json.dumps(results['results'][0]['content'], indent=2))
