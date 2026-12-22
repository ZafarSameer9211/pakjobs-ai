import requests
from bs4 import BeautifulSoup
from app.config import USER_AGENT

URL = "https://www.ppsc.gop.pk/Jobs.aspx"

r = requests.get(URL, headers={"User-Agent": USER_AGENT}, timeout=20)
print("status:", r.status_code, "| final url:", r.url, "| size:", len(r.text))

soup = BeautifulSoup(r.text, "lxml")
print("title:", soup.title.get_text(strip=True) if soup.title else None)
print("tables:", len(soup.find_all("table")), "| links:", len(soup.find_all("a")))

# Print the first 40 links: text and address
for a in soup.find_all("a", href=True)[:40]:
    print(repr(a.get_text(" ", strip=True))[:70], "->", a["href"][:90])