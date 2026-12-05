import pytest

from sloperator.runner import run_source


def run(source: str) -> str:
    """Run a program that must succeed; return its stdout."""
    result = run_source(source)
    assert result.stderr == "", result.stderr
    assert result.exit_code == 0
    return result.stdout


def fails(source: str, *, stdout: str = "") -> str:
    """Run a program that must fail at runtime; return its stderr without the trailing newline."""
    result = run_source(source)
    assert result.exit_code == 1
    assert result.stdout == stdout
    return result.stderr.rstrip("\n")


def runtime_error(message: str, line: int = 1) -> str:
    return f"SlopLang runtime error at line {line}: {message}"


# --- Operators ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("7 / 2", "3"),
        ("-7 / 2", "-3"),
        ("7 / -2", "-3"),
        ("-7 / -2", "3"),
        ("-8 / 2", "-4"),
        ("-1 / 2", "0"),
        ("2 - 3 * 4", "-10"),
        ("(2 - 3) * 4", "-4"),
        ("--5", "5"),
        ("“ab” + “cd”", "abcd"),
    ],
)
def test_arithmetic(expression: str, expected: str):
    assert run(f"hallucinate({expression})✨") == f"{expected}\n"


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("1 == 1", "✅"),
        ("✅ == 1", "❌"),  # Python would say True == 1
        ("❌ == 0", "❌"),
        ("“1” == 1", "❌"),
        ("nothing() == nothing()", "✅"),  # nil == nil
        ("nothing() == ❌", "❌"),
        ("nothing == nothing", "✅"),
        ("nothing != hallucinate", "✅"),
    ],
)
def test_equality_never_coerces(expression: str, expected: str):
    source = f"clanker nothing() {{ }}\nhallucinate({expression})✨"
    assert run(source) == f"{expected}\n"


def test_short_circuit_skips_right_operand():
    assert run("hallucinate(❌ && 1 / 0 == 0)✨\nhallucinate(✅ || 1 / 0 == 0)✨") == "❌\n✅\n"


def test_numbers_are_arbitrary_precision():
    source = """slop n = 1✨
slop i = 0✨
ralph i < 100 {
    n = n * 2✨
    i = i + 1✨
}
hallucinate(n)✨"""
    assert run(source) == "1267650600228229401496703205376\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("hallucinate(-“a”)✨", "operand of unary '-' must be a number, got string"),
        ("hallucinate(“a” < “b”)✨", "operands of '<' must be numbers, got string and string"),
        ("hallucinate(1 - ✅)✨", "operands of '-' must be numbers, got number and boolean"),
        ("hallucinate(1 && ✅)✨", "left operand of '&&' must be a boolean, got number"),
        ("hallucinate(✅ && 1)✨", "right operand of '&&' must be a boolean, got number"),
        ("ralph 0 { }", "ralph condition must be a boolean, got number"),
    ],
)
def test_runtime_type_errors(source: str, message: str):
    assert fails(source) == runtime_error(message)


def test_calling_a_non_clanker_fails_after_evaluating_the_callee():
    assert fails("hallucinate(1)(2)✨", stdout="1\n") == (
        runtime_error("can only call clankers, got nil")
    )


# --- Variables and scope -----------------------------------------------------


def test_loadbearing_allows_reading_and_slop_still_reassigns():
    source = """loadbearing LIMIT = 100✨
slop score = 10✨
score = score + 1✨
hallucinate(score + LIMIT)✨"""
    assert run(source) == "111\n"


def test_inner_slop_may_shadow_a_loadbearing():
    source = """loadbearing LIMIT = 100✨
{
    slop LIMIT = 1✨
    LIMIT = 2✨
    hallucinate(LIMIT)✨
}
hallucinate(LIMIT)✨"""
    assert run(source) == "2\n100\n"


def test_assignment_walks_up_the_scope_chain():
    source = """slop x = 1✨
{
    {
        x = 2✨
    }
}
hallucinate(x)✨"""
    assert run(source) == "2\n"


def test_loop_body_is_a_fresh_scope_each_iteration():
    source = """slop i = 0✨
ralph i < 3 {
    slop j = i * 10✨
    i = i + 1✨
}
hallucinate(i)✨"""
    assert run(source) == "3\n"


def test_identifiers_allow_digits_after_the_first_character():
    source = """clanker add2(base2, increment2) {
    ship base2 + increment2✨
}
slop score2 = 40✨
score2 = score2 + 2✨
hallucinate(add2(score2, 1))✨"""
    assert run(source) == "43\n"


def test_identifiers_cannot_start_with_a_digit():
    assert fails("slop 2score = 40✨") == (
        "SlopLang syntax error at line 1: expected a variable name after 'slop', found '2'"
    )


# --- Functions ---------------------------------------------------------------


def test_function_locals_do_not_leak_and_globals_are_visible():
    source = """slop total = 0✨
clanker add(n) {
    slop doubled = n * 2✨
    total = total + doubled✨
}
add(5)✨
hallucinate(total)✨
hallucinate(doubled)✨"""
    assert fails(source, stdout="10\n") == runtime_error("undefined variable 'doubled'", line=8)


def test_parameters_are_local_and_mutable():
    source = """slop n = 1✨
clanker bump(n) {
    n = n + 100✨
    ship n✨
}
hallucinate(bump(5))✨
hallucinate(n)✨"""
    assert run(source) == "105\n1\n"


def test_ship_unwinds_nested_blocks_and_loops():
    source = """clanker find() {
    slop i = 0✨
    ralph ✅ {
        vibe i == 3 {
            ship i✨
        }
        i = i + 1✨
    }
}
hallucinate(find())✨"""
    assert run(source) == "3\n"


def test_functions_are_first_class_values():
    source = """clanker twice(x) {
    ship x * 2✨
}
slop f = twice✨
hallucinate(f(21))✨
hallucinate(f == twice)✨
hallucinate(f == hallucinate)✨"""
    assert run(source) == "42\n✅\n❌\n"


def test_mutual_recursion():
    source = """clanker is_even(n) {
    vibe n == 0 {
        ship ✅✨
    }
    ship is_odd(n - 1)✨
}
clanker is_odd(n) {
    vibe n == 0 {
        ship ❌✨
    }
    ship is_even(n - 1)✨
}
hallucinate(is_even(10))✨
hallucinate(is_odd(7))✨
hallucinate(is_even(7))✨"""
    assert run(source) == "✅\n✅\n❌\n"


def test_recursion_below_the_cap_works():
    source = """clanker down(n) {
    vibe n == 0 {
        ship 0✨
    }
    ship 1 + down(n - 1)✨
}
hallucinate(down(400))✨"""
    assert run(source) == "400\n"


# --- Output ------------------------------------------------------------------


def test_stringify_every_value_kind():
    source = """clanker f() { }
hallucinate(0)✨
hallucinate(-42)✨
hallucinate(“str”)✨
hallucinate(✅)✨
hallucinate(❌)✨
hallucinate(f())✨
hallucinate(f)✨
hallucinate(hallucinate)✨"""
    assert run(source) == "0\n-42\nstr\n✅\n❌\nnil\n<clanker f>\n<clanker hallucinate>\n"


def test_hallucinate_accepts_any_number_of_arguments():
    source = """clanker nothing() { }
hallucinate()✨
hallucinate(“x =”, 3)✨
hallucinate(1, “two”, ✅, nothing())✨"""
    assert run(source) == "\nx = 3\n1 two ✅ nil\n"


def test_variation_selector_after_emoji_is_accepted():
    assert run("hallucinate(✅️)✨️\nhallucinate(❌️)✨️") == "✅\n❌\n"


def test_empty_program_produces_nothing():
    assert run("— nothing but a comment\n") == ""
