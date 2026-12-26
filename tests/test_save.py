"""Progress, levels and missed questions."""

import json

from pyquest.save import Save


def test_a_save_file_survives_a_restart(tmp_path):
    path = tmp_path / "save.json"
    save = Save(path)
    assert save.finish("lessons", "school/print", 10) == 10
    assert save.finish("lessons", "school/print", 10) == 0  # XP only the first time
    again = Save(path)
    assert again["xp"] == 10 and "school/print" in again["lessons"]


def test_a_damaged_file_is_put_aside(tmp_path):
    path = tmp_path / "save.json"
    path.write_text('{"xp": 12', encoding="utf-8")
    save = Save(path)
    assert save["xp"] == 0 and save.problem.read_text(encoding="utf-8") == '{"xp": 12'


def test_an_older_file_gets_the_new_settings(tmp_path):
    path = tmp_path / "save.json"
    path.write_text(json.dumps({"xp": 50, "settings": {"language": "de"}, "unknown": 1}), encoding="utf-8")
    save = Save(path)
    assert save["xp"] == 50 and save.options["language"] == "de" and save.options["sound"] == 7


def test_a_missed_question_comes_back_after_1_3_and_7_days():
    day = ["2026-01-01"]
    save = Save(None, today=lambda: day[0])
    save.miss("q")
    save.right("q")
    save.right("q")  # on the same day this changes nothing
    assert save.missed == ["q"] and not save.due
    for due in ("2026-01-02", "2026-01-05", "2026-01-12"):
        day[0] = save.after(-1)
        day[0] = due
        assert save.due == ["q"] and save.missed == ["q"]
        save.right("q")
        assert not save.due
    assert not save.missed  # learned, but it is asked again some weeks later
    day[0] = "2026-02-02"
    assert save.due == ["q"]
    save.miss("q")
    assert save.missed == ["q"] and save["memory"]["q"][2:4] == [5, 2]


def test_a_known_question_is_only_asked_again_weeks_later():
    day = ["2026-01-01"]
    save = Save(None, today=lambda: day[0])
    save.right("q")
    assert not save.missed and not save.due
    day[0] = "2026-01-22"
    assert save.due == ["q"]


def test_missed_questions_of_an_older_file_are_kept(tmp_path):
    path = tmp_path / "save.json"
    path.write_text(json.dumps({"missed": {"gym:1": ["2026-01-01"]}}), encoding="utf-8")
    save = Save(path)
    assert save.missed == ["gym:1"] == save.due


def test_levels_get_longer():
    assert [Save.level_for(xp) for xp in (0, 99, 100, 249, 250, 449, 450)] == [1, 1, 2, 2, 3, 3, 4]
