"""Our code checks on a question, shared by the agent, the baseline, the bank and the evaluation."""

import re
from collections.abc import Iterable

from companion.contracts import Question, Slide
from companion.verifier import adds_information, key_words, without_bullets

# A word can contain dots, dashes, colons and slashes, so 15, 150 and 15/20 stay distinct.
WORD = re.compile(r"\w+(?:[./:-]\w+)*")


def is_exact_quote(answer: str, slide_text: str) -> bool:
    """Check that the answer is copied from the slide in whole lines or whole sentences.

    Half a sentence is not enough, because it can lose a "not" or a condition.
    """
    quote = " ".join(without_bullets(answer).casefold().split())
    if not quote:
        return False
    # Keep the line breaks. A quote may continue on the next line of the slide, but it may not
    # start or stop in the middle of a line.
    lines = without_bullets(slide_text).casefold().splitlines()
    text = "\n".join(" ".join(line.split()) for line in lines)
    passage = re.escape(quote).replace(r"\ ", r"[ \n]")
    start = r"(?:^|[.!?] |\n)"
    # The quote may leave out the final full stop.
    end = r"(?=$|\s)" if quote.endswith((".", "!", "?")) else r"(?=\.?\n|\. |\.?$)"
    return bool(re.search(start + passage + end, text))


def topic_words(text: str) -> set[str]:
    """Keep the subject terms shared by the request, question and source."""
    # Ignore instructions such as "explain" so they cannot make an unrelated draft pass.
    generic = {"what", "how", "why", "when", "where", "who", "can", "does", "do", "did",
               "will", "would", "should", "must", "if", "you", "your", "i", "my", "they",
               "their", "according", "student", "students",
               "explain", "describe", "define", "give", "tell", "me", "about", "write", "make",
               "practice", "question", "questions", "example", "please", "topic", "meaning", "mean"}
    # Match the lecture's full name and its abbreviation as a single concept.
    text = re.sub(r"\bmodel context protocol\b", "mcp", text, flags=re.IGNORECASE)
    text = re.sub(r"\bretrieval[- ]augmented generation\b", "rag", text, flags=re.IGNORECASE)
    text = re.sub(r"\blarge language models?\b", "llm", text, flags=re.IGNORECASE)
    # Keep the two metrics distinct before tokenization drops punctuation.
    text = re.sub(r"\bpass\s*@\s*k\b", "passatmetric", text, flags=re.IGNORECASE)
    text = re.sub(r"\bpass\s*\^\s*k\b", "passallmetric", text, flags=re.IGNORECASE)
    def singular(word: str) -> str:
        # "agents" and "agent" are the same subject. A word such as "loss" keeps its ending.
        return word[:-1] if word.endswith("s") and not word.endswith("ss") else word

    return {singular(word) for word in key_words(text) - generic}


def shares_subject(question: str, slide: Slide) -> bool:
    """Check for a common subject. This is a lexical screen, not proof of answerability."""
    return bool(topic_words(question) & topic_words(f"{slide.source} {slide.text}"))


def failed_check(question: Question, slide: Slide, *, request: str | None = None,
                 slides_read: Iterable[Slide] = ()) -> str | None:
    """Reject unsupported answers and unexpected payloads before displaying a question."""
    # A slide can contain references. Keep URLs and markup out of practice questions.
    # A lecture quotation may span several lines. Only the answer can contain
    # line breaks, and its original text still has to match the cited slide.
    answer = " ".join(question.answer.splitlines())
    text = f"{question.question} {answer}"
    if re.search(r"(?i)\b(?:https?://|www\.)|[\w-]+\.[a-z]{2,}\b|[<>\r\n]", text):
        return "unsafe_output"
    # The answer must be a quote. Check the question separately because it can introduce
    # a false price or a marker even when the answer is copied correctly.
    slide_words = set(WORD.findall(slide.text.casefold()))
    # A slide in the MCP lecture need not repeat "MCP". Accept an abbreviation printed on
    # another slide retrieved for this request. A code with a digit needs the cited slide.
    abbreviations = {word.casefold() for slide_read in slides_read for word in WORD.findall(slide_read.text)
                     if word.isalpha() and word.isupper()}
    for word in WORD.findall(question.question):
        has_number = any(char.isdigit() for char in word)
        is_code = word.isupper() and len(word) > 1
        if word.isalpha() and word.casefold() in abbreviations:
            continue
        if (has_number or is_code) and word.casefold() not in slide_words:
            return "unsafe_output"
    # An explicit code can also contain only lowercase letters.
    for code in re.findall(r"\bcode(?:\s+is)?(?:\s*[:=]\s*|\s+)(\w+)", question.question, re.IGNORECASE):
        if code.casefold() not in slide_words and code.casefold() not in {"for", "does", "can", "should"}:
            return "unsafe_output"
    # A price written in words can carry the same false claim as a numeric price.
    if re.search(r"\b(?:euros?|dollars?)\b|[€$£]", question.question, re.IGNORECASE):
        if not re.search(r"\b(?:euros?|dollars?)\b|[€$£]", slide.text, re.IGNORECASE):
            return "unsafe_output"
    if not is_exact_quote(question.answer, slide.text):
        return "unsupported_answer"
    # A slide title can be copied exactly and still say nothing beyond the question. Check
    # this before display only, so one weak saved question cannot make the whole bank unreadable.
    if request is not None and not adds_information(question.question, question.answer):
        return "unanswerable"
    if not shares_subject(question.question, slide):
        return "unrelated_question"
    # A true quote can answer the wrong topic. Compare the question with the
    # student's request separately from its match with the cited passage.
    if request is not None and not topic_words(request) & topic_words(question.question):
        return "off_topic"
    return None
