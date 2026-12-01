"""Regression tests for lexical error variants that lacked coverage in test_lexer.py."""

import pytest

from sloperator.errors import LexicalError
from sloperator.lexer import tokenize


@pytest.mark.parametrize("character", ["%", "@", "~", "[", "]"])
def test_unexpected_character_names_the_offending_character(character: str):
    with pytest.raises(LexicalError) as info:
        tokenize(character)
    message = f"unexpected character '{character}'"
    assert info.value.line == 1
    assert info.value.message == message
    assert str(info.value) == f"SlopLang lexical error at line 1: {message}"


@pytest.mark.parametrize("escape", ["z", "0", "a"])
def test_unknown_escape_sequence_names_the_offending_escape(escape: str):
    with pytest.raises(LexicalError) as info:
        tokenize(f"“a\\{escape}”")
    message = f"unknown escape sequence '\\{escape}'"
    assert info.value.line == 1
    assert info.value.message == message
    assert str(info.value) == f"SlopLang lexical error at line 1: {message}"
