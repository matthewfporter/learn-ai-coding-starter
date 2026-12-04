from sloperator.runner import run_source


def test_plus_equal_adds_to_current_value_after_evaluating_the_right_side():
    source = """\
slop n = 2✨
n += 3 * 4✨
hallucinate(n)✨
"""
    result = run_source(source)
    assert (result.stdout, result.stderr, result.exit_code) == ("14\n", "", 0)


def test_plus_equal_joins_strings():
    source = """\
slop greeting = “hello”✨
greeting += “, slop”✨
hallucinate(greeting)✨
"""
    result = run_source(source)
    assert (result.stdout, result.stderr, result.exit_code) == ("hello, slop\n", "", 0)


def test_plus_equal_updates_the_nearest_binding():
    source = """\
slop n = 1✨
{
    slop n = 10✨
    n += 5✨
    hallucinate(n)✨
}
hallucinate(n)✨
"""
    result = run_source(source)
    assert (result.stdout, result.stderr, result.exit_code) == ("15\n1\n", "", 0)


def test_plus_equal_to_an_undefined_name_is_a_runtime_error():
    result = run_source("missing += 1✨\n")
    assert (result.stdout, result.stderr, result.exit_code) == (
        "",
        "SlopLang runtime error at line 1: undefined variable 'missing'\n",
        1,
    )


def test_plus_equal_to_a_loadbearing_binding_is_a_runtime_error():
    result = run_source("loadbearing LIMIT = 1✨\nLIMIT += 2✨\n")
    assert (result.stdout, result.stderr, result.exit_code) == (
        "",
        "SlopLang runtime error at line 2: cannot assign to loadbearing 'LIMIT'\n",
        1,
    )


def test_plus_equal_with_incompatible_types_is_a_runtime_error():
    result = run_source("slop n = 1✨\nn += “one”✨\n")
    assert (result.stdout, result.stderr, result.exit_code) == (
        "",
        "SlopLang runtime error at line 2: operands of '+=' must both be numbers "
        "or both be strings, got number and string\n",
        1,
    )
