"""Word statistics for plain ASCII text.

A word is a run of ASCII letters and digits, with single apostrophes allowed
between them ("don't"). Other characters, accented letters included, separate
words: that is the documented contract of this module.
"""
import re

_WORD = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)*")


def words(text: str) -> list[str]:
    """Return the words of the text, lower-cased, in order."""
    return [match.group(0).lower() for match in _WORD.finditer(text)]


def word_count(text: str) -> int:
    """Return how many words the text holds."""
    return len(words(text))


def unique_words(text: str) -> set[str]:
    """Return the distinct words of the text."""
    return set(words(text))


def longest_word(text: str) -> str:
    """Return the longest word of the text: the first on a tie, '' when there is none."""
    return max(words(text), key=len, default="")
