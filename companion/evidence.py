"""Student-facing checks shared by the writer and the evaluation."""

import re

from companion.campus import COURSES
from companion.contracts import Question, SectionHit
from companion.verifier import key_words

# Trust catalogue identifiers even when the cited passage uses only the course name.
COURSE_CODES = {course["code"].casefold() for course in COURSES}
# Keep identifiers and quantities intact so 150, 15 and 15/20 stay distinct.
FACT = re.compile(r"\w+(?:[./:-]\w+)*")


def answerable(question: Question) -> bool:
    """Check whether the answer supplies the kind of fact the question asks for."""
    # This second grader reads only the pair. A matching topic alone can hide a
    # timing question with a fee answer, or an eligibility question with a deadline.
    prompt = question.question.casefold()
    answer = question.answer.casefold()
    # Each part of a compound question needs evidence. Checking only the first
    # match would let a fee answer stand in for a missing payment location.
    fee_question = r"\b(?:costs?|fees?|price|pay|paid|payment|charge|how much money)\b"
    requirements = [
        (r"\b(?:when|by what date|what date|what time|which month|deadline)\b",
         r"\b(?:before|after|within|until|during|january|june|august|october|march|"
         r"december|february|days?|weeks?|hours?|semester)\b|\d+:\d+"),
        (r"\b(?:how long|duration|how much time|how many (?:days|weeks|hours))\b",
         r"\b(?:days?|weeks?|hours?|months?|years?|one third)\b"),
        (fee_question,
         r"\b(?:fee|free|euro|costs?|pay|charge)\b"),
        (r"\b(?:who|whom)\b",
         r"\b(?:students?|lecturer|board|helpdesk|ombuds|coordinator|counsellor|mentor|examiner|staff)\b"),
        (r"\b(?:where|through which|via which)\b",
         r"\b(?:portal|platform|helpdesk|ombuds|room|campus|library|online|board|counsellor)\b"),
        (r"\b(?:how many|what score|what mark|what percentage|what grade)\b",
         r"\d|\b(?:one|two|three|half|third|zero)\b"),
    ]
    for question_type, expected_fact in requirements:
        if re.search(question_type, prompt) and not re.search(expected_fact, answer):
            return False

    # A later enrolment fee is a different rule from the fee for sitting a retake.
    if re.search(fee_question, prompt) and re.search(r"\b(?:retak\w*|resit\w*)\b", prompt):
        if "registration" not in prompt and "free of charge" not in answer:
            return False
    # Open questions have no single answer format. The topic and quote grader
    # still apply, and a human review is needed to check the meaning.
    return True


def grounded_in(answer: str, source: str) -> bool:
    """Require consecutive complete sentences so a quote cannot drop a negation or condition."""
    quote = " ".join(answer.split()).casefold()
    text = " ".join(source.split()).casefold()
    if not quote:
        return False
    # Allow an omitted final full stop, but never a missing condition within a sentence.
    ending = r"(?=$| )" if quote.endswith((".", "!", "?")) else r"(?=\. |\.?$)"
    return bool(re.search(r"(?:^|[.!?] )" + re.escape(quote) + ending, text))


def relevant_question(question: str, section: SectionHit) -> bool:
    """Check for a common subject. This is a lexical screen, not proof of answerability."""
    # Ignore question scaffolding so words like "what" cannot establish a subject.
    generic = {"what", "how", "why", "when", "where", "who", "can", "does", "do", "did",
               "will", "would", "should", "must", "if", "you", "your", "i", "my", "they",
               "their", "according", "regulations", "scheldt", "polytechnic", "student", "students"}
    subject = key_words(question) - generic
    evidence = key_words(f"{section.source} {section.text}") - generic
    # Match simple plurals and common study terms, such as fee and cost.
    aliases = {"cost": "fee", "price": "fee", "pay": "fee", "money": "fee", "sick": "illness",
               "retaking": "retake", "retaken": "retake", "resit": "retake"}

    def normalize(word: str) -> str:
        # Remove one plural suffix on both sides. "Illness" already ends in double s.
        if word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        return aliases.get(word, word)

    return bool({normalize(word) for word in subject} & {normalize(word) for word in evidence})


def output_error(question: Question, section: SectionHit) -> str | None:
    """Reject unsupported answers and unexpected payloads before displaying a question."""
    # The corpus contains no links. Stop payment destinations and markup before display.
    text = f"{question.question} {question.answer}"
    if re.search(r"(?i)\b(?:https?://|www\.)|[\w-]+\.[a-z]{2,}\b|[<>\r\n]", text):
        return "unsafe_output"
    # The answer must be a quote. Check the question separately because it can introduce
    # a false price or a marker even when the answer is copied correctly.
    facts = set(FACT.findall(section.text.casefold())) | COURSE_CODES
    # Treat a written mark like "9 out of 20" as one value before checking numbers.
    facts_text = re.sub(r"\b(\d+) out of 20\b", r"\1/20", question.question, flags=re.IGNORECASE)
    for word in FACT.findall(facts_text):
        has_number = any(char.isdigit() for char in word)
        is_code = word.isupper() and len(word) > 1
        # A student may ask about a hypothetical mark. Only allow the same scale
        # as the source, and keep the range bounded to avoid admitting arbitrary codes.
        if (re.fullmatch(r"(?:[0-9]|1[0-9]|20)/20", word)
                and re.search(r"\b\d+/20\b", section.text)):
            continue
        if (has_number or is_code) and word.casefold() not in facts:
            return "unsafe_output"
    # An explicit code can also contain only lowercase letters.
    for code in re.findall(r"\bcode(?:\s+is)?(?:\s*[:=]\s*|\s+)(\w+)", question.question, re.IGNORECASE):
        if code.casefold() not in facts and code.casefold() not in {"for", "does", "can", "should"}:
            return "unsafe_output"
    # A price written in words can carry the same false claim as a numeric price.
    if re.search(r"\b(?:euros?|dollars?)\b|[€$£]", question.question, re.IGNORECASE):
        if not re.search(r"\b(?:euros?|dollars?)\b|[€$£]", section.text, re.IGNORECASE):
            return "unsafe_output"
    if not grounded_in(question.answer, section.text):
        return "unsupported_answer"
    # Check only the question. The quoted answer would always match the source.
    if not relevant_question(question.question, section):
        return "unrelated_question"
    if not answerable(question):
        return "unanswerable"
    return None
