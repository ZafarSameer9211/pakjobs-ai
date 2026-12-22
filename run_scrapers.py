import logging
from app.db import init_db, save_job
from app.scrapers.ppsc import PPSCScraper

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")

# Add NTSScraper(), NJPScraper() here as you build them
SCRAPERS = [PPSCScraper()]


def main():
    init_db()
    for s in SCRAPERS:
        try:
            jobs = s.run()
            new = sum(save_job(j) for j in jobs)   # True counts as 1
            logging.info("%s: found %d, new %d", s.name, len(jobs), new)
        except Exception as e:
            # Log the error and continue with the next site
            logging.error("%s failed: %s", s.name, e)


if __name__ == "__main__":
    main()