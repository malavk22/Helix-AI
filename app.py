import json
import os

from flask import Flask, render_template, request
from google import genai


app = Flask(__name__)


def get_product_answer(product_name):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "error": "Please set your GEMINI_API_KEY environment variable first."
        }

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an AI Product Analysis Assistant.

Determine whether the user's search query refers to:

- A product
- A product model
- A brand + model
- A product category
- A consumer item that someone may buy

Examples of valid products:
- Samsung Galaxy S25
- Samsung S25
- iPhone 17
- Sony WH-1000XM6
- Nike Air Max
- Office Chair
- Gaming Laptop
- Canon EOS R10

Reject only if the query is clearly:
- A person
- A place
- A movie
- A song
- An event
- A news topic
- A general question

Return ONLY valid JSON.

If NOT a product:

{{
  "is_product": false,
  "message": "Please search for a product name only."
}}

If it IS a product:

{{
  "is_product": true,
  "product": "Product Name",
  "overview": "Short overview",
  "rating": "4.5/5 because...",
  "specifications": [
    "Specification 1",
    "Specification 2",
    "Specification 3"
  ],
  "pros": [
    "Pro 1",
    "Pro 2",
    "Pro 3"
  ],
  "cons": [
    "Con 1",
    "Con 2",
    "Con 3"
  ],
  "best_for": "Target users",
  "alternatives": [
    "Alternative 1",
    "Alternative 2",
    "Alternative 3"
  ]
}}

Search Query:
{product_name}

Remember:
- Return JSON only.
- No markdown.
- No explanation.
- No code blocks.
"""

    models = ["gemini-2.5-flash", "gemini-2.0-flash"]
    response = None

    for model in models:
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
            )
            break
        except Exception as error:
            last_error = str(error)

    if response is None:
        return {
            "error": "Gemini is busy right now. Please wait a moment and try again."
        }

    try:
        text = response.text.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "is_product": True,
            "product": product_name,
            "overview": response.text,
            "rating": "Not available",
            "pros": [],
            "cons": [],
            "best_for": "Not available",
        }


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    product_name = ""

    if request.method == "POST":
        product_name = request.form.get("product_name", "").strip()

        if product_name:
            result = get_product_answer(product_name)
        else:
            result = {"error": "Please enter a product name."}

    return render_template("index.html", result=result, product_name=product_name)


if __name__ == "__main__":
    app.run(debug=True)
