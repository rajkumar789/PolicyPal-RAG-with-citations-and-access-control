from app.access import allowed_ids

CHUNKS = [{"access":"all"}, {"access":"hr"}]

def test_employee_cannot_see_hr():
    assert allowed_ids(CHUNKS, {"all"}) == [0]

def test_hr_sees_both():
    assert allowed_ids(CHUNKS, {"all", "hr"}) == [0, 1]

def test_no_groups_sees_nothing():
    assert allowed_ids(CHUNKS, set()) == []
