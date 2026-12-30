from fastapi.testclient import TestClient

from app.main import app
from app.sentiment import POSITIVE_WORDS, NEGATIVE_WORDS, analyze, find_hits

client = TestClient(app)


def test_word_lists_are_unique_and_non_empty():
    for words in (POSITIVE_WORDS, NEGATIVE_WORDS):
        assert len(words) == len(set(words))
        assert all(word.strip() for word in words)


def test_longest_match_counts_once():
    hits = find_hits("非常好用")
    assert [hit.word for hit in hits] == ["好用"]


def test_positive_text():
    result = analyze("这个产品非常好用，我很喜欢")
    assert result.label == "positive"
    assert result.score > 0


def test_negative_text():
    result = analyze("服务太差了，非常失望")
    assert result.label == "negative"
    assert result.score < 0


def test_negated_positive_text():
    result = analyze("这个功能并不好用")
    assert result.label == "negative"


def test_neutral_text_without_sentiment_words():
    result = analyze("今天下午三点开会")
    assert result.label == "neutral"
    assert result.score == 0.0


def test_analysis_is_reproducible():
    assert analyze("这个产品非常好用，我很喜欢") == analyze("这个产品非常好用，我很喜欢")


def test_score_range_and_precision():
    for text in ("非常好用", "太差了", "今天下午三点开会", "不太好用但也不算差"):
        result = analyze(text)
        assert -1.0 <= result.score <= 1.0
        assert round(result.score, 2) == result.score


def test_analyze_endpoint_returns_result():
    response = client.post("/sentiment/analyze", json={"text": "这个产品非常好用，我很喜欢"})
    assert response.status_code == 200
    body = response.json()
    assert body["label"] == "positive"
    assert body["score"] > 0


def test_blank_text_is_rejected():
    response = client.post("/sentiment/analyze", json={"text": "  \n\t "})
    assert response.status_code == 422


def test_missing_text_is_rejected():
    response = client.post("/sentiment/analyze", json={})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "text"]


def test_too_long_text_is_rejected():
    response = client.post("/sentiment/analyze", json={"text": "好" * 2001})
    assert response.status_code == 422


def test_invalid_token_is_ignored():
    response = client.post(
        "/sentiment/analyze",
        json={"text": "今天下午三点开会"},
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 200
    assert response.json()["label"] == "neutral"
