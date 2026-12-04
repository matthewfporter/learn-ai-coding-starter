# Parser conventions

## One method per grammar rule

Give every grammar production its own `Parser` method (for example `logic_or`, `comparison`,
`primary`). When adding a rule, add a method rather than inlining its parsing logic inside a
neighbor.

## Syntax errors name the found token

When a rule fails at the current token, raise through `self.expect(...)` or `self.error(...)`.
These helpers append the discovered token: `..., found '<lexeme>'`, or
`..., but reached end of file` at EOF. Never raise a bare `SlopSyntaxError` that states only
what was expected.
