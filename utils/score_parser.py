import re


def extract_scores(text):

    scores = re.findall(
        r"Score:\s*(\d+)/10",
        text
    )

    if len(scores) >= 4:

        technical = int(scores[0])
        clarity = int(scores[1])
        completeness = int(scores[2])
        confidence = int(scores[3])

        overall = round(
            (
                technical +
                clarity +
                completeness +
                confidence
            ) / 4,
            2
        )

        return {
            "technical": technical,
            "clarity": clarity,
            "completeness": completeness,
            "confidence": confidence,
            "overall": overall
        }

    return None
