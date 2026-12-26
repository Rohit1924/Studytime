# Public demo deployment

This app is a shared, anonymous demo: do not save private notes or personal data.
Visitor counts are anonymous app sessions, not verified people or page views.
On Render, the public demo accepts up to 10 shared playlists and 1,000 total
playlist videos. A saved playlist expires after 15 days without being opened or
watched, and is always removed within 30 days of fetching YouTube data. Opening
a playlist or studying it refreshes the 15-day inactivity timer, not the 30-day
maximum. Expired playlists and their videos, notes, and study sessions are
removed on API startup and when the library is accessed.
Search results are reused for 7 days, with at most 250 cached queries kept;
expired entries are purged during searches. Anonymous visits, search logs, and
study sessions older than 90 days are removed, so analytics show a rolling
90-day window rather than lifetime totals.

## Local setup

1. Create a virtual environment and install dependencies with `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env` and add a YouTube Data API key.
3. Start the API from the project root with `uvicorn main:app --app-dir backend --reload`.
4. In a second terminal, start the UI with `streamlit run frontend/app.py`.

Local SQLite is used when `DATABASE_URL` is empty. Public-demo caps and cleanup
are disabled locally, so the existing local database is left untouched. `.env`
is ignored by Git.

## Render setup (free demo)

1. Create a free Neon Postgres project and copy its connection string.
2. Push this project to a GitHub repository. Do not add `.env`, database files, or API keys.
3. In Render, create a Blueprint from that repository and select `render.yaml`.
4. When prompted, enter `YOUTUBE_API_KEY` and the Neon connection string for `DATABASE_URL`.
   Restrict the YouTube key to the YouTube Data API v3 in Google Cloud.
5. After creation, open the `studytube-frontend` service URL and check Discover and Study Analytics.

Render's free web services can spin down when idle. Neon Free is separate from Render and has
usage limits; check its current plan before relying on it for durable data. Render's free
Postgres expires after 30 days, so it is intentionally not provisioned here.
