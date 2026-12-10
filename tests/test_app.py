import pytest

from app.main import QUESTIONS, STATS, app


@pytest.fixture
def client():
    STATS.update(runden=0, punkte=0)
    return app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_data(as_text=True).strip() == "ok"


def test_start_page(client):
    r = client.get("/")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    for f in QUESTIONS:
        assert f["frage"] in html
    assert "Version lokal" in html


def test_dark_mode(client):
    html = client.get("/").get_data(as_text=True)
    assert "prefers-color-scheme: dark" in html
    assert ':root[data-theme="dark"]' in html
    assert 'id="theme-toggle"' in html


def test_dark_mode_on_result_page(client):
    html = client.post("/auswertung", data={}).get_data(as_text=True)
    assert 'id="theme-toggle"' in html


def test_version_from_env(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "a1b2c3d")
    assert "Version a1b2c3d" in client.get("/").get_data(as_text=True)


def test_all_correct(client):
    antworten = {f"q{i}": str(f["richtig"]) for i, f in enumerate(QUESTIONS)}
    html = client.post("/auswertung", data=antworten).get_data(as_text=True)
    assert f"{len(QUESTIONS)} / {len(QUESTIONS)}" in html
    assert "Falsch" not in html


def test_no_answers(client):
    r = client.post("/auswertung", data={})
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert f"0 / {len(QUESTIONS)}" in html
    assert "keine Antwort" in html


def test_invalid_answers_do_not_crash(client):
    r = client.post("/auswertung", data={"q0": "abc", "q1": "99", "q2": "-1"})
    assert r.status_code == 200
    assert f"0 / {len(QUESTIONS)}" in r.get_data(as_text=True)


def test_stats_counted(client):
    client.post("/auswertung", data={"q0": str(QUESTIONS[0]["richtig"])})
    client.post("/auswertung", data={})
    assert STATS == {"runden": 2, "punkte": 1}
    assert "Bisher 2 Runde(n)" in client.get("/").get_data(as_text=True)
