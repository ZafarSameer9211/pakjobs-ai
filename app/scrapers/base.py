import time
import requests
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from app.config import USER_AGENT, REQUEST_DELAY


class BaseScraper:
    name = "base"       # shown as the job source
    list_url = ""       # page that lists the job ads

    def allowed(self, url: str) -> bool:
        """Respect the site's robots.txt rules."""
        p = urlparse(url)
        rp = RobotFileParser(f"{p.scheme}://{p.netloc}/robots.txt")
        try:
            rp.read()
        except Exception:
            return True      # robots.txt not reachable: continue politely
        return rp.can_fetch(USER_AGENT, url)

    def fetch(self, url: str) -> str:
        """Download a page politely and return its HTML text."""
        if not self.allowed(url):
            raise PermissionError(f"robots.txt blocks {url}")
        time.sleep(REQUEST_DELAY)
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
        r.raise_for_status()  # raise an error for 404, 500, etc.
        return r.text

    def parse(self, html: str):
        """Each site overrides this and returns a list of Job objects."""
        raise NotImplementedError

    def run(self):
        return self.parse(self.fetch(self.list_url))