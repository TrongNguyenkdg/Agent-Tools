from companion.generator import parse_json


def test_parse_json_takes_the_object_out_of_prose():
    assert parse_json('Sure! {"question": "Q", "answer": "A"} Hope it helps.') == {"question": "Q", "answer": "A"}


def test_parse_json_gives_none_for_garbage():
    assert parse_json("no json here") is None
    assert parse_json('{"question": ') is None
