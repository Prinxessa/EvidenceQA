"""Small regression cases, separate from the original benchmark."""
from io import BytesIO
from unittest.mock import patch
from app import app
from evidence import evaluate


def candidate(text, answer="Friday"):
    i = text.index(answer)
    return dict(text=text, answer=answer, margin=12, start=i, end=i+len(answer))


def test_events():
    q = "When will the examination results be published?"
    for text, expected in [
        ("Scores will be published on Friday.", "Friday"),
        ("Scores are pending. Registration closes on Friday.", None),
        ("Scores were recorded on Friday.", None),
    ]:
        assert evaluate(q, candidate(text), 6, True, True)[0] == expected


def test_agreement():
    def response(text):
        return dict(best=candidate(text), hits=[], answer="Friday", threshold=6)
    with patch("app.search", side_effect=[
        response("Results will be published on Friday."),
        response("Registration closes on Friday."),
    ]):
        data = dict(mode="both", verify="on", q="When will results be published?")
        result = app.test_client().post("/ask", headers={"X-Local":"yes"}, data=data)
        assert result.status_code == 200
        assert result.json["answer"] is None
        assert "notification" in result.json["second_reason"]


def test_search():
    for term, expected in [("physician", "Boston"), ("automobile", "Paris"), ("galaxy", None)]:
        for mode in ("off", "on"):
            data = dict(q=f"Where is the {term}?", t="0", hybrid=mode, docs=[
                (BytesIO(b"The doctor is in Boston."), "office.txt"),
                (BytesIO(b"The car is in Paris."), "garage.txt"),
            ])
            r = app.test_client().post("/ask", headers={"X-Local":"yes"}, data=data)
            assert r.status_code == 200, r.data
            hits = r.json["hits"]
            if expected and mode == "on":
                assert hits and expected in hits[0]["text"], hits
                assert r.json["answer"] == expected
            else:
                assert not hits, hits
            print(term, mode, r.json["answer"])


if __name__ == "__main__":
    test_events()
    test_agreement()
    test_search()
