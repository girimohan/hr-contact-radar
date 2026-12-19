from datetime import date
from unittest.mock import Mock

from urllib3.exceptions import LocationParseError

from hrradar import enrich, http


def test_long_company_does_not_consume_site_budget(tmp_path, monkeypatch):
    worker = enrich.Enricher(tmp_path, tmp_path, date.today(), max_sites=1)
    valid = "a" * 63
    mx = Mock(return_value=True)
    monkeypatch.setattr(worker, "accepts_mail", mx)
    monkeypatch.setattr(enrich, "page", lambda url, **kw: (url, valid))
    worker.guess_domains(["b" * 64, valid])
    mx.assert_called_once_with(valid + ".fi")
    assert worker.domains == {valid: valid + ".fi"}


def test_malformed_site_skipped_during_robots_check(monkeypatch):
    client = Mock()
    client.get.side_effect = LocationParseError("invalid hostname")
    monkeypatch.setattr(http, "session", lambda: client)
    assert http.page("https://invalid.example/") is None
    assert client.get.call_count == 1
    assert http.page("https://[broken/") is None
