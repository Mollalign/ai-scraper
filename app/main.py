import os
from dotenv import load_dotenv
from scraper import fetch_website_contents
import google.generativeai as genai


# Load environment variables
load_dotenv(override=True)

# Configure Gemini
genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)



def summarize(url: str) -> str:
    website = fetch_website_contents(url)

    print(website)


    prompt = f"""
        You are a snarky assistant that analyzes the contents of a website,
        and provides a short, snarky, humorous summary, ignoring text that might be navigation related.
        Respond in markdown. Do not wrap the markdown in a code block - respond just with the markdown.

        Here are the contents of a website.
        Provide a short summary of this website.
        If it includes news or announcements, then summarize these too.

        {website}
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    return response.text

    

def display_summary(url: str):
    summary = summarize(url)
    print(summary)


# Run it
display_summary("https://evangadi.com")
