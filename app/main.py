import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

from scraper import fetch_website_contents, fetch_website_links


# ==================================================
# 1. Load environment variables
# ==================================================
load_dotenv(override=True)

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("❌ GEMINI_API_KEY not found in .env")

print("✅ Gemini API key loaded")


# ==================================================
# 2. Configure Gemini
# ==================================================
genai.configure(api_key=API_KEY)

MODEL_NAME = "gemini-2.5-flash"
model = genai.GenerativeModel(MODEL_NAME)


# ==================================================
# 3. STRONG system prompt for JSON-only output
# ==================================================
LINK_SYSTEM_PROMPT = """
You are a JSON API.

Return ONLY valid JSON.
Do NOT include explanations, markdown, or extra text.
Do NOT include backticks.

Required format:
{
  "links": [
    {"type": "about page", "url": "https://example.com/about"}
  ]
}

If no relevant links exist, return:
{
  "links": []
}
"""


# ==================================================
# 4. Build user prompt for link selection
# ==================================================
def get_links_user_prompt(url: str) -> str:
    links = fetch_website_links(url)

    prompt = f"""
Website: {url}

Below is a list of links found on the website.
Select only links useful for a company brochure
(About, Company, Products, Services, Careers).

Links:
"""
    prompt += "\n".join(links)
    return prompt


# ==================================================
# 5. SAFE Gemini JSON extraction
# ==================================================
def extract_json_from_text(text: str) -> dict:
    text = text.strip()

    if not text:
        raise ValueError("❌ Gemini returned empty output")

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        print("⚠️ Gemini raw output:")
        print(text)
        raise ValueError("❌ No JSON object found")

    json_text = text[start:end + 1]

    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        print("⚠️ Invalid JSON returned:")
        print(json_text)
        raise


# ==================================================
# 6. Select relevant links (Gemini call)
# ==================================================
def select_relevant_links(url: str) -> dict:
    print(f"🔍 Selecting relevant links for {url}")

    response = model.generate_content(
        LINK_SYSTEM_PROMPT + "\n\n" + get_links_user_prompt(url)
    )

    data = extract_json_from_text(response.text)

    links = data.get("links", [])
    print(f"✅ Found {len(links)} relevant links")
    return data


# ==================================================
# 7. Fetch landing page + selected pages
# ==================================================
def fetch_page_and_all_relevant_links(url: str) -> str:
    landing = fetch_website_contents(url)
    relevant_links = select_relevant_links(url)

    result = f"## Landing Page\n\n{landing}\n\n## Relevant Pages\n"

    for link in relevant_links["links"]:
        result += f"\n\n### {link['type'].title()}\n"
        result += fetch_website_contents(link["url"])

    return result


# ==================================================
# 8. Brochure system prompt
# ==================================================
BROCHURE_SYSTEM_PROMPT = """
You are an assistant that creates a short professional brochure
about a company using provided website content.

Rules:
- Write in Markdown
- Do NOT use code blocks
- Be clear and concise
- Include mission, products, customers, culture, and careers if available
"""


# ==================================================
# 9. Build brochure prompt
# ==================================================
def get_brochure_user_prompt(company_name: str, url: str) -> str:
    prompt = f"""
Company name: {company_name}

Below is content collected from the company website.
Create a short brochure.
"""

    prompt += fetch_page_and_all_relevant_links(url)

    return prompt[:5000]


# ==================================================
# 10. Create brochure (Gemini)
# ==================================================
def create_brochure(company_name: str, url: str) -> None:
    print(f"📝 Creating brochure for {company_name}")

    response = model.generate_content(
        BROCHURE_SYSTEM_PROMPT + "\n\n" + get_brochure_user_prompt(company_name, url)
    )

    print("\n" + "=" * 60 + "\n")
    print(response.text)
    print("\n" + "=" * 60 + "\n")


# ==================================================
# 11. Run
# ==================================================
if __name__ == "__main__":
    create_brochure("HuggingFace", "https://huggingface.co")
