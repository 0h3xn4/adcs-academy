"""Why spaced practice helps (DID-18): one text, in the CLI, the docs and the review."""


def test_why_text_is_in_the_cli_and_the_docs(capsys):
    from adcs_academy import cli, why
    from adcs_academy.paths import repo_root
    cli.main(["why"])
    out = capsys.readouterr().out
    assert why.TITLE in out and "Cepeda" in out and "References:" in out
    doc = (repo_root() / "docs" / "how-it-works.md").read_text(encoding="utf-8")
    for p in why.POINTS:
        assert p in doc


def test_review_points_to_why(monkeypatch, tmp_path, capsys):
    import datetime as dt
    monkeypatch.setenv("ADCS_ACADEMY_PROGRESS_DIR", str(tmp_path))
    from adcs_academy import drills, state
    state.record_concept("m01.elementary", False, state.today() - dt.timedelta(days=3))
    monkeypatch.setattr(drills, "run_concepts", lambda *a, **k: (0, 0))
    drills.review()
    assert "adcs-academy why" in capsys.readouterr().out
