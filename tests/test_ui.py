from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_redirects_to_ui():
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/ui/"


def test_ui_index_served():
    response = client.get("/ui/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_static_assets_served():
    css = client.get("/ui/css/styles.css")
    assert css.status_code == 200
    assert css.headers["content-type"].startswith("text/css")

    js = client.get("/ui/js/api.js")
    assert js.status_code == 200
    assert "javascript" in js.headers["content-type"]


def test_existing_routes_unaffected():
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/auth/me").status_code == 401


def test_ui_index_links_all_pages():
    body = client.get("/ui/").text
    for page in ("register.html", "login.html", "me.html", "sentiment.html"):
        assert f'href="./{page}"' in body


def test_register_page():
    response = client.get("/ui/register.html")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    body = response.text
    assert 'id="register-form"' in body
    assert 'id="username"' in body
    assert 'id="password"' in body


def test_login_page():
    response = client.get("/ui/login.html")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    body = response.text
    assert 'id="login-form"' in body
    assert 'id="username"' in body
    assert 'id="password"' in body


def test_me_page():
    response = client.get("/ui/me.html")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    body = response.text
    assert 'id="profile"' in body
    assert 'id="logout-button"' in body


def test_sentiment_page():
    response = client.get("/ui/sentiment.html")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    body = response.text
    assert 'id="sentiment-form"' in body
    assert 'id="text"' in body
