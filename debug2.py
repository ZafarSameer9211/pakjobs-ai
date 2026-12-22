import requests
from bs4 import BeautifulSoup
from app.config import USER_AGENT

URL = "https://www.ppsc.gop.pk/JobsArchive.aspx"
r = requests.get(URL, headers={"User-Agent": USER_AGENT}, timeout=20)
soup = BeautifulSoup(r.text, "lxml")

for i, t in enumerate(soup.find_all("table")):
    rows = t.find_all("tr")
    print(f"\n=== TABLE {i}: {len(rows)} rows ===")
    for row in rows[:6]:                       # first 6 rows only
        cells = [c.get_text(" ", strip=True)[:40] for c in row.find_all(["td", "th"])]
        print(cells)

print("\n=== buttons / inputs / onclick ===")
for el in soup.find_all(["input", "button"])[:15]:
    print(el.name, el.get("type"), el.get("name"), (el.get("value") or "")[:40])

print("\n=== HTML of first 1200 chars of table 0 ===")
tables = soup.find_all("table")
if tables:
    print(str(tables[0])[:1200])