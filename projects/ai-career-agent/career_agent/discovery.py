import requests

ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"

def search_jobs(query: str = "", location: str = "", remote_only: bool = False, pages: int = 2) -> list[dict]:
    """Fetch public listings from Arbeitnow and filter locally."""
    results = []
    for page in range(1, max(1, min(pages, 5)) + 1):
        response = requests.get(ARBEITNOW_URL, params={"page": page}, timeout=20)
        response.raise_for_status()
        payload = response.json()
        for item in payload.get("data", []):
            title = item.get("title", "")
            company = item.get("company_name", "")
            place = item.get("location", "")
            description = item.get("description", "")
            haystack = " ".join([title, company, place, description]).lower()
            if query and query.lower() not in haystack:
                continue
            if location and location.lower() not in place.lower():
                continue
            if remote_only and not item.get("remote", False):
                continue
            results.append({
                "title": title, "company": company, "location": place,
                "description": description, "url": item.get("url", ""),
                "tags": item.get("tags", []), "source": "Arbeitnow",
                "remote": bool(item.get("remote", False))
            })
    return results

def manual_job(title: str, company: str, location: str, description: str, url: str) -> dict:
    return {"title": title, "company": company, "location": location,
            "description": description, "url": url, "tags": [],
            "source": "Manual", "remote": False}
