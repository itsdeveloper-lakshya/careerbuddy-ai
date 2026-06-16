import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel("gemini-2.5-flash")


def extract_resume_info(resume_text):

    prompt = f"""
    Analyze the following resume.

    Extract:

    1. Skills
    2. Projects
    3. Education

    Return in clean bullet format.

    Resume:
    {resume_text}
    """

    response = model.generate_content(prompt)

    return response.text