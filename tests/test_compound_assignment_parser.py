from sloperator.lexer import TokenType, tokenize
from sloperator.parser import parse
from sloperator.parser.ast import Assign, Block, Literal


def test_plus_equal_is_tokenized_as_one_operator():
    tokens = tokenize("score += 1")
    assert [(token.type, token.lexeme) for token in tokens[:-1]] == [
        (TokenType.IDENTIFIER, "score"),
        (TokenType.PLUS_EQUAL, "+="),
        (TokenType.NUMBER, "1"),
    ]


def test_plus_equal_does_not_require_surrounding_spaces():
    tokens = tokenize("score+=1")
    assert (tokens[1].type, tokens[1].lexeme) == (TokenType.PLUS_EQUAL, "+=")


def test_plus_still_tokenizes_as_a_single_character_operator():
    tokens = tokenize("score + 1")
    assert (tokens[1].type, tokens[1].lexeme) == (TokenType.PLUS, "+")


def test_parser_builds_an_assign_for_plus_equal():
    (statement,) = parse(tokenize("score += 1✨"))
    assert isinstance(statement, Assign)
    assert statement.name.lexeme == "score"
    assert statement.operator.type is TokenType.PLUS_EQUAL
    assert statement.operator.lexeme == "+="
    assert isinstance(statement.value, Literal)
    assert statement.value.value == 1


def test_parser_still_builds_an_assign_for_plain_equals():
    (statement,) = parse(tokenize("score = 1✨"))
    assert isinstance(statement, Assign)
    assert statement.operator.type is TokenType.EQUAL
    assert statement.operator.lexeme == "="


def test_plus_equal_parses_inside_a_block():
    (block,) = parse(tokenize("{\n    score += 1✨\n}"))
    assert isinstance(block, Block)
    (statement,) = block.statements
    assert isinstance(statement, Assign)
    assert statement.operator.type is TokenType.PLUS_EQUAL
