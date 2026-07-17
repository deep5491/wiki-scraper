from flask import Flask, jsonify, render_template, request

from scraper import ScraperError, scrape

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    data = request.get_json(silent=True) or {}
    query = data.get("query", "")

    try:
        result = scrape(query)
        return jsonify(result)
    except ScraperError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception:
        return jsonify({"error": "Something went wrong reaching Wikipedia. Try again."}), 502


if __name__ == "__main__":
    app.run(debug=True)
