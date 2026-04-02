# import fitz  # PyMuPDF

# # Define your own criteria
# REQUIRED_SKILLS = ['Python', 'Django', 'JavaScript', 'SQL', 'Machine Learning']
# FEEDBACK_RULES = [
#     ("Should mention at least 3 technical skills.", lambda text: len(extract_skills(text)) >= 3),
#     ("Should contain an 'Objective' or 'Summary' section.", lambda text: 'objective' in text.lower() or 'summary' in text.lower()),
#     ("Should be under 2 pages long.", lambda text, page_count: page_count <= 2),
# ]

# def extract_text_from_pdf(path):
#     doc = fitz.open(path)
#     text = "\n".join([page.get_text() for page in doc])
#     return text, len(doc)

# def extract_skills(text):
#     found = [skill for skill in REQUIRED_SKILLS if skill.lower() in text.lower()]
#     return found

# def analyze_resume(pdf_path):
#     text, page_count = extract_text_from_pdf(pdf_path)
#     skills = extract_skills(text)

#     feedback = []
#     total_rules = len(FEEDBACK_RULES)
#     passed = 0

#     for message, rule in FEEDBACK_RULES:
#         if rule.__code__.co_argcount == 2:  # expects text and page_count
#             ok = rule(text, page_count)
#         else:
#             ok = rule(text)

#         if ok:
#             passed += 1
#         else:
#             feedback.append(message)

#     score = int((passed / total_rules) * 100)

#     return {
#         'score': score,
#         'skills': skills,
#         'feedback': feedback or ["Great job! Your resume passed all checks."]
#     }


import fitz
import google.generativeai as genai
import os


genai.configure(api_key=os.getenv("AIzaSyDzs2pJnaobf4-r8VfTQp3EaC7ZRgIqBYY"))

model = genai.GenerativeModel("gemini-1.5-flash-latest")


def extract_text_from_pdf(path):
    doc = fitz.open(path)
    text = "\n".join([page.get_text() for page in doc])
    return text

def analyze_resume(pdf_path):
    text = extract_text_from_pdf(pdf_path)

    prompt = f"""
Analyze the following resume text and return your response in this structured format (no markdown or symbols):

Score: <Give a number out of 100>

Extracted Skills: List 5–10 technical skills that are actually present in the resume (comma-separated).

Feedback:
Provide 3 improvement suggestions in short paragraph form (2–3 sentences each). If any modern or in-demand skills are missing from the resume, mention them as part of the feedback, not in the skills list.

Resume:
{text}
"""


    response = model.generate_content(prompt)
    output = response.text

    return {
        'score': extract_score(output),
        'present_skills': extract_present_skills(output),
        'feedback': extract_feedback(output)  # May contain missing skill suggestions inside
    }


import re

def extract_score(text):
    match = re.search(r'score\s*[:\-]?\s*(\d{1,3})', text, re.IGNORECASE)
    if match:
        score = int(match.group(1))
        return min(score, 100)  # Cap at 100
    return 0

def extract_present_skills(text):
    match = re.search(r'Extracted Skills\s*:\s*(.*?)(?:Score|Feedback|$)', text, re.IGNORECASE | re.DOTALL)
    if match:
        return [s.strip() for s in match.group(1).split(",") if s.strip()]
    return []


def extract_feedback(text):
    match = re.search(r'Feedback\s*:\s*(.*)', text, re.IGNORECASE | re.DOTALL)
    if match:
        raw = match.group(1).strip()
        paras = re.split(r'\n\s*\n', raw)  # split by paragraphs
        return [p.strip() for p in paras if len(p.strip()) > 10]
    return ["No specific feedback found."]


def generate_cover_letter_ai(user, job_title, company_name):
    # Replace this with actual AI model call (e.g., Gemini, GPT API)
    return f"""Dear Hiring Manager at {company_name},

I am excited to apply for the position of {job_title}. With a strong background and a passion for the field, I believe I am a great fit for your team.

I look forward to the opportunity to contribute and grow with your company.

Sincerely,
{user.get_full_name() or user.username}
"""


def generate_cover_letter_ai(user, job_title, company_name):
    prompt = f"""
    Write a professional and persuasive cover letter for the following job:
    
    Job Title: {job_title}
    Company Name: {company_name}

    The letter should sound confident, formal, and highlight transferable skills, enthusiasm for the role, and interest in the company.

    End the letter with a strong call to action and include the applicant’s name: {user.full_name if hasattr(user, 'full_name') else user.email}
    """

    try:
        response = model.generate_content(prompt)

        # Ensure response is properly formatted
        cover_letter = response.text.strip()
        return cover_letter

    except Exception as e:
        return f"Error generating cover letter: {str(e)}"
