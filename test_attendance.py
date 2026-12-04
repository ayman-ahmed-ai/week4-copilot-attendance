import pytest
from attendance import summarize as copilot_summarize


def summarize(path, threshold=75):
    result = copilot_summarize(path, threshold)
    return {
        s: {"percentage": v["attendance_percentage"], "flagged": v["below_threshold"]}
        for s, v in result.items()
    }

HEADER = "student_id,date,status\n"


def make(tmp_path, rows, header=HEADER, encoding="utf-8"):
    p = tmp_path / "a.csv"
    p.write_text(header + "".join(r + "\n" for r in rows), encoding=encoding)
    return str(p)


def test_basic_late_and_excused(tmp_path):
    r = summarize(make(tmp_path, ["S1,2026-01-01,present", "S1,2026-01-02,late",
                                  "S1,2026-01-03,absent", "S1,2026-01-04,excused"]))
    assert r["S1"]["percentage"] == pytest.approx(200 / 3, abs=0.01)
    assert r["S1"]["flagged"] is True


def test_exactly_at_threshold_is_not_flagged(tmp_path):
    rows = [f"S1,2026-01-0{i},present" for i in (1, 2, 3)] + ["S1,2026-01-04,absent"]
    assert summarize(make(tmp_path, rows))["S1"]["flagged"] is False


def test_case_and_spaces(tmp_path):
    r = summarize(make(tmp_path, ["S1,2026-01-01, Present "]))
    assert r["S1"]["percentage"] == pytest.approx(100)


def test_only_excused(tmp_path):
    r = summarize(make(tmp_path, ["S1,2026-01-01,excused"]))
    assert r["S1"] == {"percentage": None, "flagged": False}


def test_no_rows(tmp_path):
    assert summarize(make(tmp_path, [])) == {}


@pytest.mark.parametrize("rows", [
    ["S1,2026-01-01,presnt"],
    ["S1,2026-01-01,present", "S1,2026-01-01,present"],
])
def test_bad_rows(tmp_path, rows):
    with pytest.raises(ValueError):
        summarize(make(tmp_path, rows))


def test_missing_column(tmp_path):
    with pytest.raises(ValueError):
        summarize(make(tmp_path, ["S1,present"], header="student_id,status\n"))


def test_excel_bom(tmp_path):
    r = summarize(make(tmp_path, ["S1,2026-01-01,present"], encoding="utf-8-sig"))
    assert r["S1"]["percentage"] == pytest.approx(100)




def test_empty_file(tmp_path):
    with pytest.raises(ValueError):
        summarize(make(tmp_path, [], header=""))


def test_duplicate_with_spaces(tmp_path):
    with pytest.raises(ValueError):
        summarize(make(tmp_path, ["S1,2026-01-01,present", "S1,2026-01-01 ,present"]))