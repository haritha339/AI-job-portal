import requests
from bs4 import BeautifulSoup


def fetch_live_jobs(sources, limit_per_source=8):
    """Best-effort scraper: fetch job links and titles from given company pages.

    sources: list of dicts with keys: name, url
    Returns list of jobs: {title, company, location, link}
    """
    jobs = []
    headers = {"User-Agent": "Mozilla/5.0 (compatible; JobFetcher/1.0)"}
    for s in sources:
        url = s.get('url')
        company = s.get('name')
        try:
            resp = requests.get(url, headers=headers, timeout=8)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, 'html.parser')

            # Find candidate job anchors: heuristics
            anchors = soup.find_all('a', href=True)
            found = 0
            seen = set()
            for a in anchors:
                href = a['href']
                text = (a.get_text() or '').strip()
                if not text:
                    continue
                low_href = href.lower()
                if any(k in low_href for k in ['job', 'jobs', 'career', 'careers', 'position', '/openings']) or 'apply' in low_href:
                    # normalize link
                    if href.startswith('/'):
                        from urllib.parse import urljoin

                        link = urljoin(url, href)
                    else:
                        link = href
                    key = (text, link)
                    if key in seen:
                        continue
                    seen.add(key)
                    # try to extract location nearby
                    location = ''
                    parent = a.parent
                    # look for sibling text that looks like a location
                    if parent:
                        sib_text = ' '.join(t.strip() for t in parent.stripped_strings if t.strip())
                        # simple heuristic
                        if ',' in sib_text and any(char.isdigit() for char in sib_text) is False:
                            location = sib_text
                    jobs.append({'title': text, 'company': company, 'location': location or 'Remote/Varies', 'link': link})
                    found += 1
                    if found >= limit_per_source:
                        break
        except Exception:
            # ignore failures per source
            continue

    return jobs
