
import sys
import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: GEMINI_API_KEY not found. Check your .env file.")
    sys.exit(1)

genai.configure(api_key=api_key)

# If this model name errors out, check https://ai.google.dev/gemini-api/docs/models
# for the current available model names and swap it in below.
MODEL_NAME = "gemini-3.5-flash"

PROMPT_TEMPLATE = """You are an expert resume reviewer and career coach.

Analyze the following resume text and respond ONLY with valid JSON in this exact format,
no extra text before or after:

{{
  "ats_score": <number 1-10>,
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "missing_sections": ["...", "..."],
  "suggestions": ["...", "..."]
}}

Resume text:
{resume_text}
"""


def analyze_resume(resume_text: str) -> dict:
    model = genai.GenerativeModel(MODEL_NAME)
    prompt = PROMPT_TEMPLATE.format(resume_text=resume_text)

    response = model.generate_content(prompt)
    raw_text = response.text.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        raw_text = raw_text.replace("json", "", 1).strip()

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError:
        print("Could not parse Gemini's response as JSON. Raw response:\n")
        print(raw_text)
        sys.exit(1)

    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: python gemini_client.py resume_extracted.txt")
        sys.exit(1)

    txt_path = sys.argv[1]

    with open(txt_path, "r", encoding="utf-8") as f:
        resume_text = f.read()

    print("Sending resume to Gemini for analysis...\n")
    result = analyze_resume(resume_text)

    print("----- ANALYSIS RESULT -----\n")
    print(f"ATS Score: {result.get('ats_score')}/10\n")

    print("Strengths:")
    for item in result.get("strengths", []):
        print(f"  + {item}")

    print("\nWeaknesses:")
    for item in result.get("weaknesses", []):
        print(f"  - {item}")

    print("\nMissing Sections:")
    for item in result.get("missing_sections", []):
        print(f"  * {item}")

    print("\nSuggestions:")
    for item in result.get("suggestions", []):
        print(f"  -> {item}")


if __name__ == "__main__":
    main()