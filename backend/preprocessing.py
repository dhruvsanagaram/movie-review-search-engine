
import re
import html


def tokenize(text: str) -> list[str]:
    """
    Convert text into a list of lowercase tokens.

    Operations:
    1. Decode HTML entities.
    2. Convert text to lowercase.
    3. Extract word tokens using regular expressions.
    """

    if not text:
        return []

    text = html.unescape(text)
    text = text.lower()

    tokens = re.findall(r"\b\w+\b", text)

    return tokens
