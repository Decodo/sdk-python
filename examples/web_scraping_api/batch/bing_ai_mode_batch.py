import json
import os
import time

from decodo import (
    BingAiModeBatchParams,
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

batch = client.web_scraping_api.scrape_batch(
    BingAiModeBatchParams(
        target=Target.BingAiMode,
        prompt=["What is the capital of Lithuania?", "Who wrote Dune?"],
        parse=True,
    )
)

for task in batch.get("queries") or []:
    status = task["status"]

    while status == "pending":
        print(f"Polling task {task['id']}...")
        time.sleep(3)
        status = client.web_scraping_api.get_status(task["id"])["status"]

    if status != "done":
        print(f"Task {task['id']} ended with status {status!r}.")
        continue

    results = client.web_scraping_api.get_results(task["id"])

    if results:
        print(json.dumps(results["results"][0]["content"], indent=2))
