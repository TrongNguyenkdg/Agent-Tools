import json

from companion.generator import Draft, generate_question, parse_json
from companion.pipeline import build
from companion.retrieval import Chunk
from companion.verifier import NOT_IN_SOURCE, agrees
from tests.fakes import ScriptedLLM


def chunk(section: str, text: str) -> Chunk:
    # Keep a stable source ID so the test can check where the draft came from.
    return Chunk(f"exam-regulations#{section}", "Exam regulations", section, text)


def test_parse_json_takes_the_object_out_of_prose():
    assert parse_json('Sure! {"question": "Q", "answer": "A"} Hope it helps.') == {"question": "Q", "answer": "A"}


def test_parse_json_gives_none_for_garbage():
    assert parse_json("no json here") is None
    assert parse_json('{"question": ') is None


def test_generate_question_keeps_the_section_id():
    c = chunk("retake-fee", "Retake exams are free of charge.")
    client = ScriptedLLM([json.dumps({"question": "Do retakes cost money?", "answer": "free of charge"})])
    draft = generate_question(c, client)
    assert draft == Draft("Do retakes cost money?", "free of charge", "exam-regulations#retake-fee")


def test_generate_question_rejects_a_reply_without_answer():
    c = chunk("x", "text")
    client = ScriptedLLM(['{"question": "Q only"}'])
    assert generate_question(c, client) is None


def test_agrees_accepts_the_key_words_and_rejects_a_wrong_number():
    assert agrees("21", "The total is 21 ECTS.")
    assert not agrees("22", "The total is 21 ECTS.")
    assert agrees("B.105", "It is taught in room B.105.")
    assert agrees("Kris Jacobs", "Kris Jacobs teaches it.")


def test_agrees_rejects_not_in_source():
    assert not agrees("21", NOT_IN_SOURCE)
    assert not agrees("21", "")


def test_pipeline_accepts_rejects_and_counts_unparsed():
    # Exercise all three outcomes to check the rejection-rate denominator.
    good = chunk("a", "Retake exams are free of charge.")
    bad = chunk("b", "Some text about rooms.")
    broken = chunk("c", "Text that the writer fails on.")
    replies = [
        json.dumps({"question": "Do retakes cost money?", "answer": "free of charge"}),  # write a
        "Retake exams are free of charge.",                                             # verify a: agrees
        json.dumps({"question": "How many seats?", "answer": "40 seats"}),              # write b
        NOT_IN_SOURCE,                                                                  # verify b: rejects
        "no json",                                                                      # write c: unparsed
    ]
    client = ScriptedLLM(replies)
    report = build([good, bad, broken], client)

    assert report.sections == 3
    assert [d.chunk_id for d in report.accepted] == ["exam-regulations#a"]
    assert report.rejected == 1
    assert report.unparsed == 1
    assert report.rejection_rate == 0.5


def test_verifier_never_sees_the_expected_answer():
    c = chunk("a", "Retake exams are free of charge.")
    replies = [json.dumps({"question": "Do retakes cost money?", "answer": "SECRET-ANSWER-XYZ"}),
               "free of charge"]
    client = ScriptedLLM(replies)
    build([c], client)
    # Inspect the second call to make sure the verifier cannot copy the expected answer.
    verifier_prompt = client.completions.calls[1]["messages"][0]["content"]
    assert "Do retakes cost money?" in verifier_prompt
    assert "SECRET-ANSWER-XYZ" not in verifier_prompt
