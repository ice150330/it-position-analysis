import os

# Ensure DATABASE_URL points to the actual SQLite file before any app imports
os.environ["DATABASE_URL"] = "sqlite:///database/jobs.db"
