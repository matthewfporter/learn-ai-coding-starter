import pytest

from sloperator.runner import run_source


def test_not_flips_booleans():
    result = run_source("hallucinate(!✅, !❌, !!✅)✨")
    assert (result.stdout, result.stderr, result.exit_code) == ("❌ ✅ ✅\n", "", 0)


@pytest.mark.parametrize(("literal", "got"), [("1", "number"), ("“hi”", "string")])
def test_not_rejects_non_booleans(literal: str, got: str):
    result = run_source(f"hallucinate(!{literal})✨")
    assert result.stdout == ""
    assert result.exit_code == 1
    assert result.stderr == (
        f"SlopLang runtime error at line 1: operand of unary '!' must be a boolean, got {got}\n"
    )
