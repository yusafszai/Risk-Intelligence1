"""
Web Tools — Search the internet and scrape web pages for knowledge.
"""
from duckduckgo_search import DDGS
from bs4 import BeautifulSoup
import requests


def web_search(query, max_results=5):
    """Search the web using DuckDuckGo."""
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", "")
                })
        return {"success": True, "results": results}
    except Exception as e:
        return {"success": False, "error": str(e)}


def scrape_page(url, max_length=5000):
    """Scrape and extract readable text from a web page."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/120.0.0.0 Safari/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, 'html.parser')

        # Remove non-content elements
        for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            tag.decompose()

        text = soup.get_text(separator='\n', strip=True)

        # Clean up excessive whitespace
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        clean_text = '\n'.join(lines)

        return {
            "success": True,
            "content": clean_text[:max_length],
            "url": url,
            "truncated": len(clean_text) > max_length
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
