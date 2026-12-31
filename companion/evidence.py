"""Student-facing checks shared by the writer and the evaluation."""

import re
from collections.abc import Iterable

from companion.campus import COURSES
from companion.contracts import Question, SectionHit
from companion.verifier import adds_information, key_words, without_bullets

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


def grounded_in(answer: str, source: str, *, slide: bool = False) -> bool:
    """Require consecutive complete sentences so a quote cannot drop a negation or condition."""
    quote = " ".join(answer.split()).casefold()
    text = " ".join(source.split()).casefold()
    if not quote:
        return False
    # A slide can have a heading followed by a bullet. Keep the line boundaries
    # so a quotation can span both, while still rejecting a fragment inside a line.
    if slide:
        quote = " ".join(without_bullets(quote).split())
        if not quote:
            return False
        lines = without_bullets(source).casefold().splitlines()
        text = "\n".join(" ".join(line.split()) for line in lines)
        passage = re.escape(quote).replace(r"\ ", r"[ \n]")
        ending = r"(?=$|\s)" if quote.endswith((".", "!", "?")) else r"(?=\.?\n|\. |\.?$)"
        return bool(re.search(r"(?:^|[.!?] |\n)" + passage + ending, text))
    # Allow an omitted final full stop, but never a missing condition within a sentence.
    ending = r"(?=$| )" if quote.endswith((".", "!", "?")) else r"(?=\. |\.?$)"
    return bool(re.search(r"(?:^|[.!?] )" + re.escape(quote) + ending, text))


def topic_words(text: str) -> set[str]:
    """Keep the subject terms shared by the request, question and source."""
    # Ignore instructions such as "explain" so they cannot make an unrelated draft pass.
    generic = {"what", "how", "why", "when", "where", "who", "can", "does", "do", "did",
               "will", "would", "should", "must", "if", "you", "your", "i", "my", "they",
               "their", "according", "regulations", "scheldt", "polytechnic", "student", "students",
               "explain", "describe", "define", "give", "tell", "me", "about", "write", "make",
               "practice", "question", "questions", "example", "please", "topic", "meaning", "mean"}
    # Match the lecture's full name and its abbreviation as a single concept.
    text = re.sub(r"\bmodel context protocol\b", "mcp", text, flags=re.IGNORECASE)
    text = re.sub(r"\bretrieval[- ]augmented generation\b", "rag", text, flags=re.IGNORECASE)
    text = re.sub(r"\blarge language models?\b", "llm", text, flags=re.IGNORECASE)
    # Keep the two metrics distinct before tokenization drops punctuation.
    text = re.sub(r"\bpass\s*@\s*k\b", "passatmetric", text, flags=re.IGNORECASE)
    text = re.sub(r"\bpass\s*\^\s*k\b", "passallmetric", text, flags=re.IGNORECASE)
    # Match simple plurals and common study terms, such as fee and cost.
    aliases = {"cost": "fee", "price": "fee", "pay": "fee", "money": "fee", "sick": "illness",
               "retaking": "retake", "retaken": "retake", "resit": "retake"}

    def normalize(word: str) -> str:
        # Remove one plural suffix on both sides. "Illness" already ends in double s.
        if word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        return aliases.get(word, word)

    return {normalize(word) for word in key_words(text) - generic}


def relevant_question(question: str, section: SectionHit) -> bool:
    """Check for a common subject. This is a lexical screen, not proof of answerability."""
    return bool(topic_words(question) & topic_words(f"{section.source} {section.text}"))


def output_error(question: Question, section: SectionHit, *, course: bool = False,
                 request: str | None = None, retrieved: Iterable[SectionHit] = ()) -> str | None:
    """Reject unsupported answers and unexpected payloads before displaying a question."""
    # A slide can contain references. Keep URLs and markup out of practice questions.
    # A lecture quotation may span several lines. Only the answer can contain
    # line breaks, and its original text still has to match the cited slide.
    answer = " ".join(question.answer.splitlines()) if course else question.answer
    text = f"{question.question} {answer}"
    if re.search(r"(?i)\b(?:https?://|www\.)|[\w-]+\.[a-z]{2,}\b|[<>\r\n]", text):
        return "unsafe_output"
    # The answer must be a quote. Check the question separately because it can introduce
    # a false price or a marker even when the answer is copied correctly.
    facts = set(FACT.findall(section.text.casefold()))
    if not course:
        # A fictional course code cannot validate an assertion about a lecture.
        facts.update(COURSE_CODES)
    # A slide in the MCP lecture need not repeat "MCP". Accept an abbreviation printed on
    # another slide retrieved for this request. A code with a digit needs the cited slide.
    abbreviations = {word.casefold() for hit in retrieved for word in FACT.findall(hit.text)
                     if word.isalpha() and word.isupper()}
    # Treat a written mark like "9 out of 20" as one value before checking numbers.
    facts_text = question.question
    if not course:
        facts_text = re.sub(r"\b(\d+) out of 20\b", r"\1/20", facts_text, flags=re.IGNORECASE)
    for word in FACT.findall(facts_text):
        has_number = any(char.isdigit() for char in word)
        is_code = word.isupper() and len(word) > 1
        # A student may ask about a hypothetical mark. Only allow the same scale
        # as the source, and keep the range bounded to avoid admitting arbitrary codes.
        if (not course and re.fullmatch(r"(?:[0-9]|1[0-9]|20)/20", word)
                and re.search(r"\b\d+/20\b", section.text)):
            continue
        if word.isalpha() and word.casefold() in abbreviations:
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
    if not grounded_in(question.answer, section.text, slide=course):
        return "unsupported_answer"
    # A slide title can be copied exactly and still say nothing beyond the question. Check
    # this before display only, so one weak saved pair cannot make the whole bank unreadable.
    if course and request is not None and not adds_information(question.question, question.answer):
        return "unanswerable"
    if not relevant_question(question.question, section):
        return "unrelated_question"
    # A true quote can answer the wrong topic. Compare the question with the
    # student's request separately from its match with the cited passage.
    if request is not None and not topic_words(request) & topic_words(question.question):
        return "off_topic"
    # The workshop's fee, deadline and enrolment rules are specific to regulations.
    if not course and not answerable(question):
        return "unanswerable"
    return None
