import re
from typing import List


WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    text = text.replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = WHITESPACE_RE.sub(" ", text)
    return text.strip()


def split_sentences(doc) -> List[str]:
    return [sent.text.strip() for sent in doc.sents if sent.text.strip()]


def valid_token(token, min_length: int) -> bool:
    return token.is_alpha and len(token.text) >= min_length
