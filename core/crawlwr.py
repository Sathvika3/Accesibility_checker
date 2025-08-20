import requests

def fetch_html(url: str, headers: dict = None) -> str:
    """
    Fetch the raw HTML of the URL using requests.
    """
    headers = headers or {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    return resp.text
