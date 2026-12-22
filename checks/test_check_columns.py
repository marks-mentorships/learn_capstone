import pytest
from conftest import need
from pipeline.check_columns import check_columns


def problem(tmp_path, header, expected, delimiter=","):
    path = tmp_path / "file.csv"
    path.write_text(header + "\n")
    try:
        check_columns(path, expected, delimiter)
    except ValueError as e:
        return str(e)
    return ""


def test_the_right_columns_pass(tmp_path):
    need(not problem(tmp_path, "city;region", ["city", "region"], ";"), "A file with the expected columns must not raise an error")
    need(not problem(tmp_path, "b,a", ["a", "b"]), "The order of the columns must not matter")


@pytest.mark.parametrize("header, names", [("user_id", ["email"]), ("user_id,mail,email", ["mail"]), ("login,phone", ["user_id", "email", "login", "phone"])],
                         ids=["column missing", "new column", "all columns renamed"])
def test_a_changed_file_stops(tmp_path, header, names):
    message = problem(tmp_path, header, ["user_id", "email"])
    need(message, f"Header `{header}` with user_id and email expected must raise ValueError")
    left_out = [n for n in names if n not in message]
    need(not left_out, f"The message must name every missing and every unexpected column. {', '.join(left_out)} is not in it: {message}")
