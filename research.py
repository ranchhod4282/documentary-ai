import os, requests

def research_topic(topic: str, api_key: str, max_results: int = 8):
    if not api_key:
        return []
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": api_key,
        "query": topic + " history archaeology reliable sources",
        "search_depth": "advanced",
        "max_results": max_results,
        "include_answer": True,
        "include_raw_content": False,
    }
    r = requests.post(url, json=payload, timeout=45)
    r.raise_for_status()
    data = r.json()
    results = []
    if data.get("answer"):
        results.append({"title": "Tavily summary", "url": "", "content": data["answer"]})
    for item in data.get("results", []):
        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "content": item.get("content", "")
        })
    return results
