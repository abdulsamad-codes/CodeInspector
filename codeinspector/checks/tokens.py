"""Indentation and punctuation spacing, read from the tokens."""

import io
import tokenize

CLOSERS = {",", ";", ":", ")", "]", "}"}
OPENERS = {"(", "[", "{"}


def token_problems(source):
    """Return indent and spacing problems as (rule, line, ...)."""
    reader = io.StringIO(source).readline
    found, brackets, previous = [], [], None
    for token in tokenize.generate_tokens(reader):
        if token.type == tokenize.INDENT:
            found += _indent_problem(token)
        if token.type == tokenize.OP:
            found += _spacing_problem(token, (previous, brackets))
            _track(token.string, brackets)
        previous = token
    return found


def _indent_problem(token):
    indent = token.string
    if "\t" not in indent and len(indent) % 4 == 0:
        return []
    message = "Indentation is not a multiple of four spaces."
    hint = "Indent each level with four spaces."
    return [("indent-width", token.start[0], message, hint)]


def _spacing_problem(token, context):
    previous, brackets = context
    in_slice = token.string == ":" and brackets[-1:] == ["["]
    if token.string not in CLOSERS or in_slice or previous is None:
        return []
    same_line = previous.end[0] == token.start[0]
    if not same_line or previous.end[1] == token.start[1]:
        return []
    message = f"Space before '{token.string}'."
    hint = "Remove the space."
    return [("space-before-punctuation", token.start[0], message, hint)]


def _track(text, brackets):
    if text in OPENERS:
        brackets.append(text)
    elif text in CLOSERS - {",", ";", ":"} and brackets:
        brackets.pop()
