from pathlib import Path

from sloperator.runner import run_source

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def test_equality_output():
    result = run_source((EXAMPLES / "equality.slop").read_text(encoding="utf-8"))
    assert (result.stdout, result.stderr, result.exit_code) == (
        "✅\n❌\n❌\n",
        "",
        0,
    )


def test_hooks_output():
    result = run_source((EXAMPLES / "hooks.slop").read_text(encoding="utf-8"))
    assert (result.stdout, result.stderr, result.exit_code) == (
        "hooks work\n",
        "",
        0,
    )


def test_short_circuit_output():
    result = run_source((EXAMPLES / "short-circuit.slop").read_text(encoding="utf-8"))
    assert (result.stdout, result.stderr, result.exit_code) == (
        "❌\n✅\n",
        "",
        0,
    )
