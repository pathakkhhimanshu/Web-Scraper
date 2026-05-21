"""
Main entry point for the DataPulse dashboard. 
Handles the web routes, triggers synchronous scrapes, and passes stats to the UI.
"""

from flask import Flask, render_template, redirect, url_for, flash
import database
import scraper

app = Flask(__name__)
# Hardcoded for local dev ease of use; would hook into os.environ in prod
app.secret_key = "datapulse-dev-secret-change-in-prod"

# Ensure SQLite schema exists before handling any incoming traffic
database.init_db()


@app.route("/")
def dashboard():
    """Fetches records and aggregate data from SQLite to render the main UI."""
    items = database.get_all_items()
    stats = database.get_stats()
    return render_template("dashboard.html", items=items, stats=stats)


@app.route("/scrape")
def trigger_scrape():
    """
    Triggers the scraper inline. 
    Note: Kept synchronous for local simplicity, but would offload 
    to a background task worker (Celery/RQ) if scaling.
    """
    try:
        result = scraper.run_scraper()
        inserted = database.insert_scraped_items(result["items"])

        flash(
            f"Scrape complete! Parsed {len(result['items'])} books across "
            f"{result['pages_scraped']} page(s). Added {inserted} new items.",
            "success",
        )

        if result["errors"] > 0:
            flash(
                f"Encountered errors on {result['errors']} page(s). Check app logs.",
                "warning",
            )

    except Exception as e:
        # Catch-all to ensure a bad scrape attempt doesn't crash the web server
        flash(f"Scraper failed unexpectedly: {e}", "danger")

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)