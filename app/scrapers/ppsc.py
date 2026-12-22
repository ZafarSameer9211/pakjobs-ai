from datetime import datetime
from urllib.parse import urljoin, quote
from bs4 import BeautifulSoup
from app.models import Job
from app.scrapers.base import BaseScraper

ARCHIVE_URL = "https://www.ppsc.gop.pk/JobsArchive.aspx"
MAX_ARCHIVE = 60   # keep only the 60 newest advertisements


def to_iso(text: str):
    """Turn 15-06-2026 or 15/06/2026 into 2026-06-15."""
    text = text.strip()
    for fmt in ("%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            pass
    return text or None


def abs_link(base: str, href: str) -> str:
    """Make a full link and encode spaces (PPSC file names contain spaces)."""
    return urljoin(base, quote(href.strip(), safe="/:%?=&#"))


class PPSCScraper(BaseScraper):
    name = "PPSC"
    list_url = "https://www.ppsc.gop.pk/Jobs.aspx"

    def run(self):
        # Open ads (Jobs page) + recent ads from the archive page
        jobs = self.parse(self.fetch(self.list_url))
        archive = self.parse(self.fetch(ARCHIVE_URL), base=ARCHIVE_URL)
        return jobs + archive[:MAX_ARCHIVE]

    def parse(self, html: str, base: str = None):
        base = base or self.list_url
        soup = BeautifulSoup(html, "lxml")
        jobs = []
        for table in soup.find_all("table"):
            rows = table.find_all("tr")
            if not rows:
                continue
            headers = [c.get_text(" ", strip=True).upper()
                       for c in rows[0].find_all(["th", "td"])]
            if "POST NAME" in headers:            # Jobs page: one row per post
                jobs += self._parse_posts(rows, headers, base)
            elif "ADVERTISEMENT NO" in headers:   # Archive: one row per ad PDF
                jobs += self._parse_ads(rows, headers, base)
        return jobs

    def _row_data(self, row, headers):
        cells = row.find_all("td")
        if len(cells) < len(headers):
            return None
        return dict(zip(headers, [c.get_text(" ", strip=True) for c in cells]))

    def _parse_posts(self, rows, headers, base):
        jobs = []
        for row in rows[1:]:
            data = self._row_data(row, headers)
            if not data:
                continue
            a = row.find("a", href=True)
            if a and not a["href"].lower().startswith("javascript"):
                link = abs_link(base, a["href"])
            else:
                link = base                        # no direct link: use the page
            jobs.append(Job(
                title=f"{data['POST NAME']} (Ad {data.get('AD NO', '')})",
                organization=data.get("DEPARTMENT"),
                source=self.name,
                link=link,
                deadline=to_iso(data.get("CLOSING DATE", "")),
            ))
        return jobs

    def _parse_ads(self, rows, headers, base):
        jobs = []
        for row in rows[1:]:
            data = self._row_data(row, headers)
            a = row.find("a", href=True)
            if not data or not a:
                continue
            jobs.append(Job(
                title=f"PPSC Advertisement No {data['ADVERTISEMENT NO']}",
                source=self.name,
                link=abs_link(base, a["href"]),   # the PDF with all posts
                deadline=to_iso(data.get("CLOSING DATE", "")),
            ))
        return jobs