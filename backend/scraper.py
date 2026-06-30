import logging
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

HEADERS = {'User-Agent': 'Mozilla/5.0 (compatible; JobTrackerBot/1.0)'}
TIMEOUT = 8


def scrape_jd(url):
    """
    Attempt to extract company name and role title from a JD URL.
    Returns dict with 'company', 'role', 'error'. Any field may be None.
    Checks Open Graph tags first, then falls back to <title> parsing.
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.warning('scrape_jd: fetch failed for %s — %s', url, e)
        return {'company': None, 'role': None, 'error': str(e)}

    soup = BeautifulSoup(resp.text, 'html.parser')

    # Try Open Graph tags — LinkedIn and most job boards populate these
    og_title = soup.find('meta', property='og:title')
    og_site = soup.find('meta', property='og:site_name')

    role = None
    company = None

    if og_title:
        role = og_title.get('content', '').strip()
    if og_site:
        company = og_site.get('content', '').strip()

    # Fall back to <title> — common format: "Role at Company | Board"
    if not role and not company:
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.text.strip()
            # Try to split on " at " which LinkedIn and many boards use
            if ' at ' in title:
                parts = title.split(' at ', 1)
                role = parts[0].strip()
                company = parts[1].split('|')[0].strip()
            else:
                role = title.split('|')[0].strip()

    logger.info('scrape_jd: url=%s role=%r company=%r', url, role, company)
    return {'company': company, 'role': role, 'error': None}
