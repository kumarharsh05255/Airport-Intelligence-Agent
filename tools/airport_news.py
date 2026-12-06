
import json
import os

import requests
from dotenv import load_dotenv
from langchain.tools import tool


load_dotenv()

API_KEY = os.getenv("NEWSAPI_KEY")
BASE_URL = "https://newsapi.org/v2/everything"


@tool
def airport_news(airport_code: str) -> dict:
    """Get recent news related to an airport."""

    if not API_KEY:
        return {"error": "NEWSAPI_KEY is not configured."}

    airport_code = airport_code.strip().upper()

    if not airport_code:
        return {"error": "Airport code is required."}

    try:
        # Get airport details from the shared reference file.
        with open("airports.json", "r", encoding="utf-8") as file:
            airports = json.load(file)

        airport = next(
            (a for a in airports if a["code"] == airport_code),
            None
        )

        if not airport:
            return {
                "error": f"Airport code '{airport_code}' not found."
            }

        airport_name = f"{airport['name']} {airport['city']}"

        params = {
            "q": f'"{airport_name}"',
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": 10,
            "apiKey": API_KEY,
        }

        response = requests.get(
            BASE_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        if data.get("status") != "ok":
            return {
                "error": data.get("message", "News API request failed.")
            }

        articles = []

        for article in data.get("articles", []):
            articles.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "source": article.get("source", {}).get("name"),
                "published_at": article.get("publishedAt"),
                "url": article.get("url"),
            })

        return {
            "airport": airport_code,
            "airport_name": airport_name,
            "article_count": len(articles),
            "articles": articles,
        }

    except FileNotFoundError:
        return {"error": "airports.json was not found."}

    except requests.RequestException as e:
        return {"error": f"News API request failed: {str(e)}"}

    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}
