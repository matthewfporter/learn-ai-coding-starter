from sloperator.runner import run_source


def test_false_condition_skips_loop_body():
    result = run_source("ralph ❌ {\n    hallucinate(“never”)✨\n}")
    assert (result.stdout, result.stderr, result.exit_code) == ("", "", 0)
