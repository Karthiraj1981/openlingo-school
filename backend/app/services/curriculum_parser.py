import re
from typing import Any


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    try:
        from io import BytesIO
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(pdf_bytes))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages_text).strip()
    except Exception:
        return ""


def parse_syllabus_into_chapters(
    raw_text: str,
    subject_name: str,
    grade_level: str,
) -> list[dict[str, Any]]:
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    chapters: list[dict[str, Any]] = []
    current_chapter: dict[str, Any] | None = None

    for line in lines:
        if re.match(r"^(chapter|unit|module)\s+\d+", line, flags=re.IGNORECASE):
            current_chapter = {"title": line, "topics": []}
            chapters.append(current_chapter)
        else:
            if current_chapter is None:
                current_chapter = {
                    "title": f"Chapter 1: {subject_name} Foundations ({grade_level})",
                    "topics": [],
                }
                chapters.append(current_chapter)
            topic_title = re.sub(r"^[-*•\d\.\)]+\s*", "", line)[:140]
            if topic_title:
                current_chapter["topics"].append(topic_title)

    if not chapters:
        chapters = [
            {
                "title": f"Chapter 1: Core {subject_name} ({grade_level})",
                "topics": [f"Introduction to {subject_name}", f"Key Problem Solving in {subject_name}"],
            }
        ]

    structured: list[dict[str, Any]] = []
    for c_idx, ch in enumerate(chapters):
        topic_names = ch["topics"] or [f"{ch['title']} Overview"]
        structured_topics = []
        for t_idx, t_name in enumerate(topic_names):
            structured_topics.append(
                {
                    "title": t_name,
                    "order_index": t_idx,
                    "estimated_minutes": 10,
                    "explanation": (
                        f"In **{t_name}** ({subject_name}, {grade_level}), we break down the core idea into "
                        f"clear visual steps and check your intuition before moving to practice problems."
                    ),
                    "learning_objectives": [
                        f"Explain the core concept behind {t_name}",
                        f"Apply {t_name} to a guided example",
                    ],
                    "practice_questions": [
                        {
                            "id": f"q-{c_idx}-{t_idx}-1",
                            "type": "multiple_choice",
                            "prompt": f"Which approach best helps when solving a problem on '{t_name}'?",
                            "options": [
                                "Identify given information and apply the core rule step by step",
                                "Guess the final answer without checking units or definitions",
                                "Skip intermediate steps even when unsure",
                            ],
                            "answer": "Identify given information and apply the core rule step by step",
                            "hint": "Break the problem down into small, verifiable steps.",
                        },
                        {
                            "id": f"q-{c_idx}-{t_idx}-2",
                            "type": "fill_blank",
                            "prompt": f"Complete the study rule: Reviewing '{t_name}' right before it fades boosts long-term _____.",
                            "options": [],
                            "answer": "memory",
                            "hint": "Starts with 'm' — spaced repetition strengthens retention.",
                        },
                    ],
                }
            )
        structured.append(
            {
                "title": ch["title"],
                "order_index": c_idx,
                "topics": structured_topics,
            }
        )
    return structured
