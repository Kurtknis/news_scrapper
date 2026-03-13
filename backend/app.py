import os
from concurrent.futures import ThreadPoolExecutor

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv

from scraper import scrape_latest_news
from ai_summarizer import summarize_article

load_dotenv()

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"], supports_credentials=True)

_last_articles = []
_executor= ThreadPoolExecutor(max_workers=5)


def _safe_article_dict(art) -> dict:
    if not isinstance(art, dict):
        return {
            "title": "No title",
            "url": "",
            "published_date": "N/A",
            "summary": "",
            "source": "",
        }
    title = art.get("title", "") or "No title"
    raw_content = art.get("raw_content", "") or ""
    summary = summarize_article(title, raw_content)
    return {
        "title": title,
        "url": art.get("url", "") or "",
        "published_date": art.get("published_date", "N/A") or "N/A",
        "summary": summary,
        "source": art.get("source", "") or "",
    }



@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    try:
        global _last_articles
        data = request.get_json()
        if data is None:
            data = {}
        if not isinstance(data, dict):
            data = {}
        keyword = (data.get("keyword") if isinstance(data, dict) else "") or ""
        if hasattr(keyword, "strip"):
            keyword = keyword.strip()
        else:
            keyword = str(keyword).strip()
        max_articles_val = data.get("max_articles", 5) if isinstance(data, dict) else 5
        try:
            max_articles = max(1, min(int(max_articles_val), 20))
        except (TypeError, ValueError):
            max_articles = 5

        if not keyword:
            return jsonify({"error": "Keyword is required"}), 400

        raw = scrape_latest_news(keyword, max_articles)
        if raw is None:
            raw = []
        if not isinstance(raw, list):
            raw = []

        if not raw:
            _last_articles = []
            return jsonify({
                "articles": [],
                "error":"Scraping gagal atau artikel tidak ditemukan",
                "message":"No articles found or scraping failed",
            }), 404

        _last_articles = [_safe_article_dict(art) for art in raw]
        return jsonify({"articles": _last_articles})
    except Exception as e:
        print("API scrape error:", e)
        return jsonify({
            "error": "Scraping gagal atau artikel tidak ditemukan",
            "detail": "scraping failed or site structure changed",
        }), 500


@app.route("/api/export/pdf", methods=["GET"])
def api_export_pdf():
    global _last_articles
    try:
        if not _last_articles:
            return jsonify({"error": "No articles to export. Scrape first."}), 400
        from fpdf import FPDF
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Helvetica", "", 10)
        for i, art in enumerate(_last_articles, 1):
            if not isinstance(art, dict):
                continue
            title = art.get("title", "") or "No title"
            pdf.multi_cell(0, 6, f"{i}. {title}", ln=True)
            pdf.set_font("", "I", 9)
            date_str = art.get("published_date", "N/A") or "N/A"
            url_str = art.get("url", "") or ""
            pdf.multi_cell(0, 5, f"Date: {date_str} | {url_str}", ln=True)
            pdf.set_font("", "", 10)
            summary = art.get("summary", "") or ""
            pdf.multi_cell(0, 5, summary, ln=True)
            pdf.ln(4)
        path = os.path.join(os.path.dirname(__file__), "export_articles.pdf")
        pdf.output(path)
        return send_file(path, as_attachment=True, download_name="news_articles.pdf", mimetype="application/pdf")
    except Exception as e:
        print("Export PDF error:", e)
        return jsonify({"error": "Export failed"}), 500


@app.route("/api/export/excel", methods=["GET"])
def api_export_excel():
    global _last_articles
    try:
        if not _last_articles:
            return jsonify({"error": "No articles to export. Scrape first."}), 400
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment
        wb = Workbook()
        ws = wb.active
        ws.title = "Articles"
        ws.append(["No", "Title", "Date", "Summary", "URL"])
        for col in range(1, 6):
            ws.cell(1, col).font = Font(bold=True)
        for i, art in enumerate(_last_articles, 1):
            if not isinstance(art, dict):
                continue
            ws.append([
                i,
                art.get("title", "") or "",
                art.get("published_date", "N/A") or "N/A",
                art.get("summary", "") or "",
                art.get("url", "") or "",
            ])
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=5):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        path = os.path.join(os.path.dirname(__file__), "export_articles.xlsx")
        wb.save(path)
        return send_file(path, as_attachment=True, download_name="news_articles.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as e:
        print("Export Excel error:", e)
        return jsonify({"error": "Export failed"}), 500


if __name__ == "__main__":
    app.run(port=5000, debug=True)
