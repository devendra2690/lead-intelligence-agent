import os
import yaml
from serpapi import GoogleSearch
from dotenv import load_dotenv

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")

def load_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def fetch():
    config = load_config()
    queries = config['search']['queries']
    results_per_query = config['search']['results_per_query']

    all_results = []
    seen_urls = set()

    for query in queries:
        print(f"Searching: {query}")
        try:
            search = GoogleSearch({
                "q": query,
                "num": results_per_query,
                "tbs": "qdr:w",        # last 7 days
                "gl": "in",            # India
                "hl": "en",            # English
                "api_key": SERPAPI_KEY
            })

            results = search.get_dict()
            items = results.get("organic_results", [])

            for item in items:
                url = item.get("link", "")
                if url in seen_urls:
                    continue
                seen_urls.add(url)

                all_results.append({
                    'title':   item.get("title", ""),
                    'snippet': item.get("snippet", ""),
                    'url':     url,
                    'query':   query
                })

        except Exception as e:
            print(f"Error on query '{query}': {e}")
            continue

    print(f"Hunter found {len(all_results)} raw results.")
    return all_results