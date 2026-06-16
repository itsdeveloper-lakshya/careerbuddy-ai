import json

from utils.gemini_helper import model


def generate_roadmap(
    resume_text,
    role
):

    with open(
        "data/role_skills.json",
        "r"
    ) as file:

        role_data = json.load(file)

    required_skills = role_data.get(
        role,
        []
    )

    found_skills = []

    resume_lower = resume_text.lower()

    for skill in required_skills:

        if skill.lower() in resume_lower:

            found_skills.append(skill)

    missing_skills = list(
        set(required_skills)
        - set(found_skills)
    )

    prompt = f"""
You are an experienced career mentor.

Target Role:
{role}

Current Skills:
{found_skills}

Missing Skills:
{missing_skills}

Create a personalized 6-week roadmap.

Requirements:

1. Week-wise plan
2. Skills to learn
3. Mini projects
4. Interview preparation tips
5. Keep roadmap practical
6. Focus heavily on missing skills

Format:

# Personalized Learning Roadmap

## Week 1
...

## Week 2
...

continue until Week 6
"""

    try:

        response = model.generate_content(
            prompt
        )

        return response.text

    except Exception as e:

        return f"Error: {str(e)}"

