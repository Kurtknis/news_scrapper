import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
}


def _safe_text(el) -> str:
    if el is None:
        return ""
    try:
        return el.get_text(strip=True) if hasattr(el, "get_text") else str(el).strip()
    except Exception:
        return ""


def _safe_attr(el, attr: str, default: str = "") -> str:
    if el is None:
        return default
    if not hasattr(el, "get"):
        return default
    try:
        return el.get(attr, default) or default
    except Exception:
        return default


def _parse_detik_article(url: str, fallback_title: str = "") -> tuple[str, str, str]:
    title = fallback_title or "No title"
    published_date = "Tanggal tidak tersedia"
    raw_content = ""

    if not url or not isinstance(url, str):
        return title, published_date, raw_content

    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return title, published_date, raw_content
        soup = BeautifulSoup(r.text, "html.parser")
        if not soup:
            return title, published_date, raw_content

        title_tag = soup.select_one("h1.detail__title")
        title = title_tag.get_text(strip=True) if title_tag else title

        date_tag = soup.select_one("div.detail__date")
        if date_tag:
            published_date = date_tag.get_text(strip=True) or published_date

        content_div = soup.select_one("div.detail__body-text")
        if not content_div:
            content_div = soup.select_one("div.read__content")
        paragraphs = content_div.find_all("p") if content_div else []
        raw_content = " ".join(p.get_text(strip=True) for p in paragraphs)[:3000]

        print("Scraped Detik title:", title)
    except Exception as e:
        print("Scraper error (parse Detik article):", e)

    return title, published_date, raw_content


def _parse_kompas_article(url: str, fallback_title: str = "") -> tuple[str, str, str]:
    title = fallback_title or "No title"
    published_date = "Tanggal tidak tersedia"
    raw_content = ""

    if not url or not isinstance(url, str):
        return title, published_date, raw_content

    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return title, published_date, raw_content
        soup = BeautifulSoup(r.text, "html.parser")
        if not soup:
            return title, published_date, raw_content

        title_tag = soup.select_one("h1.read__title")
        title = title_tag.get_text(strip=True) if title_tag else title

        date_tag = soup.select_one("div.read__time")
        if date_tag:
            published_date = date_tag.get_text(strip=True) or published_date

        content_div = soup.select_one("div.read__content")
        if not content_div:
            content_div = soup.select_one("div.detail__body-text")
        paragraphs = content_div.find_all("p") if content_div else []
        raw_content = " ".join(p.get_text(strip=True) for p in paragraphs)[:3000]

        print("Scraped Kompas title:", title)
    except Exception as e:
        print("Scraper error (parse Kompas article):", e)

    return title, published_date, raw_content


def _scrape_detik(keyword: str, max_articles: int) -> list[dict]:
    articles = []
    items = []
    try:
        url = f"https://www.detik.com/search/searchall?query={quote_plus(keyword)}"
        print("Scraping URL (Detik):", url)
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            print("Detik search status:", resp.status_code)
            resp = requests.get("https://news.detik.com/indeks", headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                return []
            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.select("a[href*='/berita/']")[: max_articles * 3] if soup else []
        else:
            soup = BeautifulSoup(resp.text, "html.parser")
            if soup:
                items = soup.select("article a[href*='detik.com'], .media__link, a[href*='/berita/']") or []
            else:
                items = []
    except Exception as e:
        print("Scraper error (Detik):", e)
        try:
            resp = requests.get("https://news.detik.com/indeks", headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                return []
            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.select("a[href*='/berita/']")[: max_articles * 3] if soup else []
        except Exception as e2:
            print("Scraper error (Detik fallback):", e2)
            return []

    if not isinstance(items, list):
        items = []

    seen = set()
    for item in items:
        if len(articles) >= max_articles:
            break
        if item is None:
            continue
        link = item if getattr(item, "name", None) == "a" else (item.find("a", href=True) if hasattr(item, "find") else None)
        if link is None:
            continue
        url = (_safe_attr(link, "href") or "").strip()
        if not url or url in seen or ("/berita/" not in url and "/news/" not in url):
            continue
        if not url.startswith("http"):
            url = "https://news.detik.com" + url if url.startswith("/") else "https://news.detik.com/" + url
        seen.add(url)
        title_el = link.select_one("h2, h3, .media__title, .title") if hasattr(link, "select_one") else None
        # Initial guess from listing, will be overridden by article page
        listing_title = _safe_text(title_el) or _safe_text(link) or "No title"
        # Parse article page to get accurate title, date, content
        title, published_date, raw_content = _parse_detik_article(url, listing_title)
        articles.append({
            "title": title,
            "url": url,
            "published_date": published_date,
            "raw_content": raw_content,
            "source": "detik",
        })
    print("Detik articles found:", len(articles))
    return articles


def _scrape_kompas(keyword: str, max_articles: int) -> list[dict]:
    articles = []
    items = []
    try:
        url = f"https://www.kompas.com/search/{quote_plus(keyword)}"
        print("Scraping URL (Kompas):", url)
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            print("Kompas search status:", resp.status_code)
            return []
        soup = BeautifulSoup(resp.text, "html.parser")
        if soup:
            items = soup.select("article, .article__list__title a, a[href*='/read/']")[: max_articles * 3] or []
        else:
            items = []
    except Exception as e:
        print("Scraper error (Kompas):", e)
        return []

    if not isinstance(items, list):
        items = []

    seen = set()
    for item in items:
        if len(articles) >= max_articles:
            break
        if item is None:
            continue
        link = item if getattr(item, "name", None) == "a" else (item.find("a", href=True) if hasattr(item, "find") else None)
        if link is None:
            continue
        url = (_safe_attr(link, "href") or "").strip()
        if not url or url in seen or "/read/" not in url:
            continue
        if not url.startswith("http"):
            url = "https://www.kompas.com" + url
        seen.add(url)
        title_el = link.select_one("h2, .article__title, .article__list__title") if hasattr(link, "select_one") else None
        # Initial guess from listing, will be overridden by article page
        listing_title = _safe_text(title_el) or _safe_text(link) or "No title"
        # Parse article page to get accurate title, date, content
        title, published_date, raw_content = _parse_kompas_article(url, listing_title)
        articles.append({
            "title": title,
            "url": url,
            "published_date": published_date,
            "raw_content": raw_content,
            "source": "kompas",
        })
    print("Kompas articles found:", len(articles))
    return articles


def scrape_latest_news(keyword: str, max_articles: int = 5) -> list[dict]:
    articles = []
    try:
        if not keyword or not isinstance(keyword, str):
            return []
        keyword = keyword.strip()
        if not keyword:
            return []
        max_articles = max(1, min(int(max_articles), 20))
        per = (max_articles + 1) // 2
        detik = _scrape_detik(keyword, per)
        kompas = _scrape_kompas(keyword, max_articles - len(detik))
        if not isinstance(detik, list):
            detik = []
        if not isinstance(kompas, list):
            kompas = []
        articles = (detik + kompas)[:max_articles]
        print("Scraping total articles found:", len(articles))
    except Exception as e:
        print("Scraper error (scrape_latest_news):", e)
        return []
    return articles
