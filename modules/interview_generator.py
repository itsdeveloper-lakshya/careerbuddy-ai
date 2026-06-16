from utils.gemini_helper import model


def generate_questions(resume_text, role):

    prompt = f"""
    Act as a senior interviewer hiring for {role}.

    Candidate Resume:
    {resume_text}

    Create:

    ## Technical Questions (5)
    Cover:
    - Python
    - Data Structures
    - Machine Learning
    - Deep Learning
    - Role-specific concepts

    ## Project-Based Questions (3)
    Based on projects in the resume.

    ## HR Questions (3)

    Rules:
    - Questions only
    - Short and clear
    - Maximum 25 words per question
    - No explanations
    - No answers
    - Markdown format

    Make the questions realistic and commonly asked in internships and placement interviews.
    """

    try:
        response = model.generate_content(prompt)

        return response.text

    except Exception as e:
        return f"Error: {e}"