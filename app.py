from flask import Flask, render_template, request, jsonify
import requests
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.text_rank import TextRankSummarizer
import re
from flask_cors import CORS
import html
import logging

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

API_KEY = "36db2c8b196e4ce49839c8257bb7d345"

INDIAN_COMPANIES = [
    "Reliance Industries", "Tata Consultancy Services", "HDFC Bank",
    "Infosys", "ICICI Bank", "Hindustan Unilever",
    "State Bank of India", "Bajaj Finance", "Bharti Airtel",
    "Kotak Mahindra Bank"
]

# --- Summarizer ---
def summarize_text(text, sentences_count=10, min_words=70, max_words=400):
    try:
        cleaned = re.sub(r'\s+', ' ', text.strip())
        parser = PlaintextParser.from_string(cleaned, Tokenizer("english"))
        summarizer = TextRankSummarizer()
        summary = summarizer(parser.document, sentences_count)
        summary_text = ' '.join([str(sentence) for sentence in summary])

        # ✅ Ensure summary is within 70 - 400 words
        words = summary_text.split()
        if len(words) < min_words:
            summary_text = " ".join(words)
        elif len(words) > max_words:
            summary_text = " ".join(words[:max_words]) + "..."

        return summary_text
    except Exception:
        logger.exception("Summarization failed")
        return ""


@app.route('/')
def index():
    return render_template('index.html', companies=INDIAN_COMPANIES)


@app.route('/fetch_news', methods=['POST'])
def fetch_news():
    try:
        selected_companies = request.json.get('companies', [])
        news_items = []

        if not API_KEY:
            return jsonify({"error": "Missing NewsAPI key"}), 400

        # ✅ If no company selected, fetch general latest market news
        if not selected_companies:
            params = {
                'q': "stock market OR business OR finance",
                'apiKey': API_KEY,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': 50
            }
            response = requests.get("https://newsapi.org/v2/everything", params=params, timeout=10)
            if response.status_code == 200:
                articles = response.json().get('articles', [])
                articles.sort(key=lambda x: x.get('publishedAt', ''), reverse=True)
                for article in articles:
                    title = (article.get('title') or '').strip()
                    content = article.get('description') or article.get('content') or ''
                    content = sanitize_text(content)
                    if not content or content == '[Removed]':
                        continue
                    news_items.append({
                        "title": title,
                        "content": content,
                        "source": article.get('source', {}).get('name', 'Unknown'),
                        "publishedAt": article.get('publishedAt', ''),
                        "url": article.get('url'),
                        "is_real": True
                    })
            return jsonify(news_items)

        # ✅ Otherwise, fetch news for selected companies
        for company in selected_companies:
            params = {
                'q': f"\"{company}\"",
                'apiKey': API_KEY,
                'sortBy': 'publishedAt',
                'language': 'en',
                'pageSize': 50
            }
            response = requests.get("https://newsapi.org/v2/everything", params=params, timeout=10)

            if response.status_code == 200:
                articles = response.json().get('articles', [])
                articles.sort(key=lambda x: x.get('publishedAt', ''), reverse=True)

                for article in articles:
                    title = (article.get('title') or '').strip()
                    content = article.get('description') or article.get('content') or ''
                    content = sanitize_text(content)
                    if not content or content == '[Removed]':
                        continue

                    # ✅ Only filter if company is in default Indian list
                    if company in INDIAN_COMPANIES:
                        if not title.lower().startswith(company.lower()):
                            continue

                    news_items.append({
                        "title": title,
                        "content": content,
                        "source": article.get('source', {}).get('name', 'Unknown'),
                        "publishedAt": article.get('publishedAt', ''),
                        "url": article.get('url'),
                        "is_real": True
                    })

        return jsonify(news_items)
    except Exception:
        logger.exception("Error in fetch_news")
        return jsonify({"error": "Failed to fetch news"}), 500


# --- Sanitize text to remove HTML, JS, placeholders ---
def sanitize_text(text):
    if not text:
        return ""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    # Remove JavaScript fragments like "window.open(...)"
    text = re.sub(r'window\.open\(.*?\);', ' ', text)
    # Remove "return false;" fragments
    text = re.sub(r'return false;?', ' ', text, flags=re.IGNORECASE)
    # Remove [+123 chars] markers
    text = re.sub(r'\[\+\d+\schars\]', ' ', text)
    # Unescape HTML entities (&amp; → &)
    text = html.unescape(text)
    # Collapse multiple spaces
    return re.sub(r'\s+', ' ', text).strip()


# --- Summarization endpoint ---
@app.route('/summarize', methods=['POST'])
def summarize():
    try:
        news_items = request.json.get('news', [])
        if not news_items:
            return jsonify({"error": "No news items provided"}), 400

        # ✅ If only one article passed, summarize only that
        if len(news_items) == 1:
            item = news_items[0]
            text = f"{item.get('title', '')}. {item.get('content', '')}"
            summary = summarize_text(text, sentences_count=5, min_words=70, max_words=400)
            return jsonify({"summary": summary})

        # ✅ Otherwise, summarize everything together
        parts = []
        for item in news_items:
            if item.get('title'):
                parts.append(item['title'])
            if item.get('content'):
                parts.append(item['content'])
        full_text = " ".join(parts)

        summary = summarize_text(full_text, sentences_count=15, min_words=70, max_words=400)
        return jsonify({"summary": summary})

    except Exception:
        logger.exception("Error in summarization")
        return jsonify({"error": "Failed to generate summary"}), 500


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False, host='127.0.0.1', port=5000)
