from app.scrapers.ppsc import PPSCScraper

HEADER = ("<tr><th>SR NO</th><th>AD NO</th><th>CASE NO</th><th>POST NAME</th>"
          "<th>FEE (Rs)</th><th>DEPARTMENT</th><th>AD DATE</th>"
          "<th>CLOSING DATE</th></tr>")

ROW = ("<tr><td>23</td><td>06/2026</td><td>104C2026</td>"
       "<td>JUNIOR PSYCHOLOGIST</td><td>600</td>"
       "<td>PUNJAB PUBLIC SERVICE COMMISSION, LAHORE</td>"
       "<td>31-05-2026</td><td>15-06-2026</td></tr>")


def test_parse_reads_table_rows():
    jobs = PPSCScraper().parse(f"<table>{HEADER}{ROW}</table>")
    assert len(jobs) == 1
    job = jobs[0]
    assert job.title.startswith("JUNIOR PSYCHOLOGIST")
    assert job.deadline == "2026-06-15"          # converted to ISO date
    assert job.organization.startswith("PUNJAB PUBLIC")


def test_header_only_table_gives_no_jobs():
    # This is exactly what the site shows when no ads are open
    assert PPSCScraper().parse(f"<table>{HEADER}</table>") == []
    
ARCHIVE = ('<table><thead><tr><th>SR NO</th><th>ADVERTISEMENT NO</th>'
           '<th>ADVERTISEMENT DATE</th><th>CLOSING DATE</th></tr></thead>'
           '<tbody><tr><td>1</td><td><a href="Adds/Advt No-13-2026 22-11-2026.pdf">'
           ' 13/2026</a></td><td>22-11-2026</td><td>07-12-2026</td></tr>'
           '</tbody></table>')


def test_archive_row_becomes_one_job_per_advertisement():
    jobs = PPSCScraper().parse(ARCHIVE)
    assert len(jobs) == 1
    assert jobs[0].title == "PPSC Advertisement No 13/2026"
    assert jobs[0].deadline == "2026-12-07"
    assert " " not in jobs[0].link            # spaces must be encoded    