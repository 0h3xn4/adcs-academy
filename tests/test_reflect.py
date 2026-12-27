"""Optional reflection after a lesson (DID-21)."""

import datetime as dt


def test_reflect_saves_shows_again_at_review_and_removes(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("ADCS_ACADEMY_PROGRESS_DIR", str(tmp_path))
    from adcs_academy import cli, content, drills, state
    assert cli.main(["reflect", "m01.L3", "the", "sign", "of", "q4"]) == 0
    note = state.load()["reflections"]["m01.L3"]
    assert note["text"] == "the sign of q4"
    for c in content.lesson("m01.L3").concepts:
        state.record_concept(c, False, state.today() - dt.timedelta(days=2))
    monkeypatch.setattr(drills, "run_concepts", lambda *a, **k: (0, 0))
    capsys.readouterr()
    drills.review()
    assert f"Your note on m01.L3 ({note['date']}): the sign of q4" in capsys.readouterr().out
    from adcs_academy.reflect import save
    save("m01.L3", "  ")
    assert "m01.L3" not in state.load()["reflections"]


def test_reflect_asks_and_keeps_the_note_on_enter(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("ADCS_ACADEMY_PROGRESS_DIR", str(tmp_path))
    from adcs_academy import state
    from adcs_academy.reflect import QUESTION, run
    assert run("m02.L1", input_fn=lambda _: "parallel axis sign") is True
    assert run("m02.L1", input_fn=lambda _: "") is False
    out = capsys.readouterr().out
    assert QUESTION in out and "Your note of" in out
    assert state.load()["reflections"]["m02.L1"]["text"] == "parallel axis sign"


def test_every_lesson_offers_the_reflection_after_check_yourself():
    from adcs_academy import content, selfcheck
    from adcs_academy.paths import repo_root
    for les in content.all_lessons():
        text = (repo_root() / les.source).read_text(encoding="utf-8")
        assert f"`adcs-academy reflect {les.id}`" in text, les.id
        assert all("adcs-academy reflect" not in q.text for q in selfcheck.questions(les.id))
