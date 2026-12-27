
.. image:: https://img.shields.io/pypi/v/ansiwrap.svg
   :target: https://pypi.org/project/ansiwrap

.. image:: https://github.com/jonathaneunice/ansiwrap/actions/workflows/ci.yml/badge.svg
   :target: https://github.com/jonathaneunice/ansiwrap/actions/workflows/ci.yml

.. image:: https://img.shields.io/pypi/pyversions/ansiwrap.svg
   :target: https://pypi.org/project/ansiwrap

.. figure:: https://raw.githubusercontent.com/jonathaneunice/ansiwrap/main/docs/images/ansiwrap-concept.png
   :alt: ansiwrap: textwrap that understands ANSI color codes

   ``textwrap`` is fooled by ANSI escape codes; ``ansiwrap`` is not.

``ansiwrap`` wraps text, like the standard ``textwrap`` module.
But it also correctly wraps text that contains ANSI control
sequences that colorize or style text.

Where ``textwrap`` is fooled by the raw string length of those control codes,
``ansiwrap`` is not; it understands that however much those codes affect color
and display style, they have no logical length.

The API mirrors the ``wrap``, ``fill``, and ``shorten``
functions of ``textwrap``. For example::

    from colors import *     # ansicolors on PyPI
    from ansiwrap import *

    s = ' '.join([red('this string'),
                  blue('is going on a bit long'),
                  green('and may need to be'),
                  color('shortened a bit', fg='purple')])

    print('-- original string --')
    print(s)
    print('-- now filled --')
    print(fill(s, 20))
    print('-- now shortened / truncated --')
    print(shorten(s, 20, placeholder='...'))

It also exports several other functions:

* ``ansilen`` (giving the effective length of a string, ignoring ANSI control codes)
* ``ansi_terminate_lines`` (propagates control codes though a list of strings/lines
  and terminates each line.)
* ``strip_color`` (removes ANSI control codes from a string)

See also the enclosed ``demo.py``.

Keeping existing line breaks
----------------------------

``fill`` treats its input as one paragraph. Setting ``replace_whitespace=False``
keeps newline characters, but the wrapper still counts them as whitespace
within that paragraph. To restart the width calculation at each newline,
split the text first.

Each wrapped line resets active styles so that printing it on its own won't
color whatever comes next. If a color spans a newline, pass all the original
lines through ``ansi_terminate_lines`` together before calling ``fill``.
That reopens the color on the next line, even across separate calls::

    from ansiwrap import ansi_terminate_lines, fill, strip_color

    text = "\x1b[31mone two\nred\x1b[0m end\n"
    lines = ansi_terminate_lines(text.split("\n"))
    result = "\n".join(fill(line, width=5) for line in lines)

    assert strip_color(result) == "one\ntwo\nred\nend\n"
    assert result.split("\n")[2].startswith("\x1b[31mred")
