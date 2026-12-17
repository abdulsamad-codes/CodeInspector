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
        found += _problems_at(token, (previous, brackets))
        previous = token
    return found


def _problems_at(token, context):
    found = []
    if token.type == tokenize.INDENT:
        found = _indent_problem(token)
    elif token.type == tokenize.OP:
        found = _spacing_problem(token, context)
        _track(token.string, context[1])
    return found


def _indent_problem(token):
    indent = token.string
    found = []
    if "\t" in indent or len(indent) % 4:
        message = "Indentation is not a multiple of four spaces."
        hint = "Indent each level with four spaces."
        found = [("indent-width", token.start[0], message, hint)]
    return found


def _spacing_problem(token, context):
    previous, brackets = context
    in_slice = token.string == ":" and brackets[-1:] == ["["]
    found = []
    is_closer = token.string in CLOSERS and not in_slice
    if is_closer and _is_spaced(previous, token):
        message = f"Space before '{token.string}'."
        hint = "Remove the space."
        found = [("space-before-punctuation", token.start[0], message, hint)]
    return found


def _is_spaced(previous, token):
    return (
        previous is not None
        and previous.end[0] == token.start[0]
        and previous.end[1] != token.start[1]
    )


def _track(text, brackets):
    if text in OPENERS:
        brackets.append(text)
    elif text in CLOSERS - {",", ";", ":"} and brackets:
        brackets.pop()
