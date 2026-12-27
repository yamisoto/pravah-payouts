from pathlib import Path

from payouts.merchants import is_valid_ifsc, load_branch_directory

FIXTURE = Path(__file__).parent / "fixtures" / "branch_directory.csv"


def test_directory_loads_every_branch_with_a_valid_ifsc():
    directory = load_branch_directory(FIXTURE)
    assert len(directory) == 420
    assert all(is_valid_ifsc(code) for code in directory)


def test_lookup_city_by_ifsc():
    assert load_branch_directory(FIXTURE)["PRVH0100001"] == "Pune"
