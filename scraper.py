import requests
from datetime import datetime, timedelta

# CPV codes relevant to Rad1x (IT Services, Telecom, Software, Network)
# 72* = IT services, 64* = Telecom, 48* = Software packages
RELEVANT_CPV_ROOTS = ["72", "64", "48"]

def build_cpv_query(date_str):
    """
    Build a TED expert query filtering by date and CPV codes relevant to Rad1x.
    """
    cpv_conditions = " OR ".join([f"classification-cpv = {cpv}*" for cpv in RELEVANT_CPV_ROOTS])
    return f"publication-date = {date_str} AND ({cpv_conditions})"

def get_tenders(days_back=1):
    """
    Fetches ALL tenders published in the last X days from TED API v3,
    pre-filtered by CPV codes relevant to IT/Telecom/Software.
    Uses pagination to retrieve all results.
    """
    url = "https://api.ted.europa.eu/v3/notices/search"

    # TED uses YYYYMMDD format
    target_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y%m%d")
    expert_query = build_cpv_query(target_date)

    all_notices = []
    page = 1
    limit = 100

    print(f"Fetching tenders for {target_date} (CPV: IT/Telecom/Software) via TED v3 API...")

    while True:
        payload = {
            "query": expert_query,
            "fields": [
                "publication-number",
                "notice-title",
                "description-glo",
                "description-proc",
                "classification-cpv"
            ],
            "page": page,
            "limit": limit,
            "scope": "ALL"
        }

        try:
            response = requests.post(url, json=payload, timeout=30)
            if response.status_code != 200:
                print(f"Error fetching page {page}: HTTP {response.status_code}")
                print(f"Response: {response.text[:500]}")
                break

            data = response.json()
            notices = data.get("notices", [])
            total = data.get("totalNoticeCount", 0)

            all_notices.extend(notices)
            print(f"  Page {page}: fetched {len(notices)} notices (total so far: {len(all_notices)} / {total})")

            if not notices or len(all_notices) >= total:
                break

            page += 1

        except Exception as e:
            print(f"Error fetching tenders on page {page}: {e}")
            break

    print(f"Done. Total notices fetched: {len(all_notices)}")
    return all_notices


if __name__ == "__main__":
    tenders = get_tenders()
    if tenders:
        print("\nSample notice:")
        print("  Keys:", list(tenders[0].keys()))
        for t in tenders[:5]:
            title = t.get('notice-title', {})
            if isinstance(title, dict):
                title = title.get('eng', list(title.values())[0] if title else 'N/A')
            print(f"  ID: {t.get('publication-number')} | Title: {title[:80]}")
