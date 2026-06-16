import json
import re


def analyze_skill_gap(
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

    result = f"""
# Skill Gap Analysis

## Current Skills

{chr(10).join([f"- {skill}" for skill in found_skills])}

## Missing Skills

{chr(10).join([f"- {skill}" for skill in missing_skills])}

## Skill Match

{round((len(found_skills) / len(required_skills)) * 100, 2)} %
"""

    return result

