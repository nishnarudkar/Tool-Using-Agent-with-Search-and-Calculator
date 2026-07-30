from serpapi import GoogleSearch
from config import SERPAPI_KEY

def web_search(query):

    search = GoogleSearch({
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": 3
    })

    results = search.get_dict()

    if "error" in results:
        return f"SerpAPI Error: {results['error']}"

    if "answer_box" in results:

        if "answer" in results["answer_box"]:
            return results["answer_box"]["answer"]

    if "organic_results" in results:
        return results["organic_results"][0]["snippet"]

    return "No information found."