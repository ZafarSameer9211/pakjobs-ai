import os

# Folder for the database file (created if missing)
DATA_DIR = os.getenv("DATA_DIR", "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "jobs.db")

# Identify our bot honestly; good scraping manners
USER_AGENT = "PakJobsAI-student-project/0.1"

# Seconds to wait before each request so we never overload a site
REQUEST_DELAY = float(os.getenv("REQUEST_DELAY", "2"))