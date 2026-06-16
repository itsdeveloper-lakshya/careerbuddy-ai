from utils.gemini_helper import model


def evaluate_answer(question, answer):

    prompt = f"""
You are a senior technical interviewer.

Evaluate the candidate's answer.

QUESTION:
{question}

CANDIDATE ANSWER:
{answer}

Evaluate using the following format:

# Evaluation Report

## Technical Accuracy
Score: X/10

## Clarity
Score: X/10

## Completeness
Score: X/10

## Confidence
Score: X/10

## Strengths
- Point 1
- Point 2
- Point 3

## Areas for Improvement
- Point 1
- Point 2
- Point 3

## Suggested Ideal Answer
Provide a concise ideal answer.

Rules:
- Be honest.
- Give realistic scores.
- Keep feedback professional.
- Return ONLY the report.
"""

    try:

        response = model.generate_content(
            prompt
        )

        return response.text

    except Exception as e:

        return f"Error evaluating answer: {str(e)}"

