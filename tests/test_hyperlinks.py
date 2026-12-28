"""Terminal hyperlink layout and continuity through the public API."""

import textwrap

import pytest

from ansiwrap import ansi_terminate_lines, ansilen, fill, shorten, strip_color, wrap

ST = "\x1b\\"
OPEN = "\x1b]8;id=42;https://example.org/a-long-path?x=1;y=2" + ST
CLOSE = "\x1b]8;;" + ST


def test_caption_width():
    """Reproduce #9 with repeated links and visible punctuation.

    URI characters and parameters must not occupy columns.
    """
    text = (OPEN + "This is a link" + CLOSE + ". ") * 10
    plain = "This is a link. " * 10
    assert strip_color(text) == plain
    assert ansilen(text) == len(plain)
    assert strip_color(fill(text)) == textwrap.fill(plain)


@pytest.mark.parametrize("end", [ST, "\a"])
def test_link_breaks(end):
    """Keep the link intact through word and line breaks.

    Preserve the opening parameters and scope for both terminators.
    """
    start = OPEN.replace(ST, end)
    stop = CLOSE.replace(ST, end)
    assert wrap(start + "abcde fg" + stop + "!", 3) == [
        start + "abc" + stop,
        start + "de" + stop,
        start + "fg" + stop + "!",
    ]
    assert ansi_terminate_lines([start + "ab", "cd" + stop]) == [
        start + "ab" + stop,
        start + "cd" + stop,
    ]


def test_link_boundary():
    """Keep indentation, truncation markers and other text outside links.

    A closing link must not cancel text styles or change later words.
    """
    text = OPEN + "one two" + CLOSE
    assert wrap(text, 5, indent=2) == ["  " + OPEN + word + CLOSE for word in ("one", "two")]
    assert shorten(text + " three", 6, placeholder="...") == OPEN + "one" + CLOSE + "..."
    assert strip_color(fill("\x1b[31m" + text + "\x1b[0m", 3)) == "one\ntwo"
    assert strip_color("\x1b]8;;unterminated") == "\x1b]8;;unterminated"
    assert strip_color("\x1b]0;title\a") == "\x1b]0;title\a"


def test_controls_at_spaces():
    """Keep separate links and background resets on the correct side of a space.

    The same URI may appear more than once with plain text in between.
    """
    linked = OPEN + "\x1b[41mone\x1b[0m" + CLOSE
    text = linked + " " + OPEN + "two" + CLOSE
    assert wrap(text, 80) == [text]
    assert wrap(text, 3) == [linked, OPEN + "two" + CLOSE]
    assert shorten("a " + OPEN + " b" + CLOSE, 20) == "a " + OPEN + "b" + CLOSE
    assert wrap("\x1b[2K" + linked, 80) == ["\x1b[2K" + linked]
