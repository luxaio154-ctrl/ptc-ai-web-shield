# test_gemini.py - manual Gemini API smoke test

import os

from dotenv import load_dotenv


def main() -> None:
    import google.generativeai as genai

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise SystemExit("GEMINI_API_KEY is missing")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")

    response = model.generate_content(
        "พูดว่า 'PTC AI Web Shield พร้อมใช้งาน!' เป็นภาษาไทย"
    )

    print("ตอบกลับจาก AI:")
    print(response.text)


if __name__ == "__main__":
    main()
