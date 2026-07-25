from flask import Flask, render_template, request, redirect, url_for, jsonify
import os

import db
import scanner

app = Flask(__name__)
db.init_db()

# Start the background scanner as soon as the app module loads, so it
# also runs correctly under a production server (gunicorn) and not just
# python app.py directly.
scanner.start_background_scanner()


@app.route("/")
def index():
    searches = db.get_saved_searches(active_only=False)
    alerts = db.get_recent_alerts(limit=30)
    return render_template("index.html", searches=searches, alerts=alerts)


@app.route("/searches", methods=["POST"])
def create_search():
    db.add_saved_search(
        name=request.form["name"].strip(),
        city=request.form["city"].strip().lower(),
        keywords=request.form.get("keywords", "").strip(),
        exclude_keywords=request.form.get("exclude_keywords", "").strip(),
        min_price=request.form.get("min_price") or None,
        max_price=request.form.get("max_price") or None,
    )
    return redirect(url_for("index"))


@app.route("/searches/<int:search_id>/toggle", methods=["POST"])
def toggle_search(search_id):
    active = request.form.get("active") == "1"
    db.toggle_saved_search(search_id, active)
    return redirect(url_for("index"))


@app.route("/searches/<int:search_id>/delete", methods=["POST"])
def remove_search(search_id):
    db.delete_saved_search(search_id)
    return redirect(url_for("index"))


@app.route("/scan-now", methods=["POST"])
def scan_now():
    result = scanner.scan_once()
    return jsonify(result)


@app.route("/api/alerts")
def api_alerts():
    return jsonify(db.get_recent_alerts(limit=30))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port, debug=False)
