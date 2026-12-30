import json
from pathlib import Path

from preprocessing import clean_text


FALLBACK_MESSAGE = (
    "Sorry, I don't know the answer to that yet. "
    "Try asking about college hours, courses, admissions, or facilities."
)
DATA_ERROR_MESSAGE = (
    "Sorry, I can't read the FAQ information. Check that faqs.json is in "
    "the same folder as app.py and that its information is valid."
)


def load_faqs():
    """Read valid FAQ entries from the JSON file next to this Python file."""
    faq_file = Path(__file__).with_name("faqs.json")

    try:
        with faq_file.open("r", encoding="utf-8") as file:
            faqs = json.load(file)
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(faqs, list):
        return []

    # Ignore incomplete entries so one bad entry does not break the chatbot.
    good_faqs = []
    for faq in faqs:
        if not isinstance(faq, dict):
            continue

        question = faq.get("question")
        keywords = faq.get("keywords")
        answer = faq.get("answer")

        if (
            isinstance(question, str)
            and question.strip()
            and isinstance(keywords, list)
            and all(isinstance(word, str) for word in keywords)
            and isinstance(answer, str)
            and answer.strip()
        ):
            good_faqs.append(faq)

    return good_faqs


def get_answer(user_question):
    """Find and return the answer with the most matching keywords."""
    cleaned_question = clean_text(user_question)
    if not cleaned_question:
        return "Please type a question so I can try to help."

    faqs = load_faqs()
    if not faqs:
        return DATA_ERROR_MESSAGE

    question_words = set(cleaned_question.split())
    best_answer = None
    best_score = 0

    for faq in faqs:
        score = 0
        for keyword in faq["keywords"]:
            cleaned_keyword = clean_text(keyword)
            if not cleaned_keyword:
                continue

            keyword_words = set(cleaned_keyword.split())

            # Multi-word keywords must appear together; single words match
            # whole words only (so "art" will not match "starting").
            if len(keyword_words) > 1:
                if f" {cleaned_keyword} " in f" {cleaned_question} ":
                    score += len(keyword_words)
            elif cleaned_keyword in question_words:
                score += 1

        if score > best_score:
            best_score = score
            best_answer = faq["answer"]

    if best_answer is None:
        return FALLBACK_MESSAGE

    return best_answer
