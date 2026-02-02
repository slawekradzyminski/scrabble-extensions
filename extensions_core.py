from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set, Tuple

POLISH_ORDER = "AĄBCĆDEĘFGHIJKLŁMNŃOÓPRSŚTUWYZŹŻ"
Row = Tuple[str, str, str]


def normalize_inputs(inputs: Sequence[str], names: Sequence[str] | None) -> List[Tuple[str, str]]:
    if not names:
        return [(inp, Path(inp).stem.upper()) for inp in inputs]
    if len(names) != len(inputs):
        raise ValueError("Provide the same number of --dict-name entries as --input.")
    return list(zip(inputs, names))


def load_words(path: Path, min_len: int, max_len: int) -> Tuple[List[str], Set[str], Set[str]]:
    max_len_ext = max_len + 1
    output_words: List[str] = []
    ext_words: Set[str] = set()
    words_set: Set[str] = set()
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            word = line.strip().lower()
            if not word or word in ext_words:
                continue
            length = len(word)
            if length <= max_len_ext:
                ext_words.add(word)
                if length <= max_len:
                    words_set.add(word)
            if min_len <= length <= max_len:
                output_words.append(word)
    return output_words, ext_words, words_set


def compute_extensions(
    ext_words: Iterable[str], words_set: Set[str], min_len: int, max_len: int
) -> Tuple[Dict[str, Set[str]], Dict[str, Set[str]]]:
    left: Dict[str, Set[str]] = defaultdict(set)
    right: Dict[str, Set[str]] = defaultdict(set)
    for word in ext_words:
        if len(word) < 2:
            continue
        base_left = word[1:]
        if min_len <= len(base_left) <= max_len and base_left in words_set:
            left[base_left].add(word[0])
        base_right = word[:-1]
        if min_len <= len(base_right) <= max_len and base_right in words_set:
            right[base_right].add(word[-1])
    return left, right


def build_sort_order() -> Dict[str, int]:
    return {ch: i for i, ch in enumerate(POLISH_ORDER)}


def polish_sort_key(word: str, order: Dict[str, int]) -> Tuple[int, ...]:
    return tuple(order.get(ch.upper(), 999) for ch in word)


def format_letters(letters: Iterable[str], order: Dict[str, int]) -> str:
    letters_upper = [ch.upper() for ch in letters]
    letters_sorted = sorted(letters_upper, key=lambda ch: (order.get(ch, 999), ch))
    return " ".join(letters_sorted)


def build_rows(
    output_words: Sequence[str],
    left: Dict[str, Set[str]],
    right: Dict[str, Set[str]],
    order: Dict[str, int],
    min_len: int,
    max_len: int,
) -> List[Row]:
    rows: List[Row] = []
    for word in sorted(output_words, key=lambda w: (polish_sort_key(w, order), w)):
        left_letters = left.get(word, set())
        right_letters = set() if len(word) == max_len else right.get(word, set())
        left_text = format_letters(left_letters, order)
        right_text = format_letters(right_letters, order)
        rows.append((word.upper(), left_text, right_text))
    return rows


def build_rows_for_dictionary(path: Path, min_len: int, max_len: int) -> List[Row]:
    output_words, ext_words, words_set = load_words(path, min_len, max_len)
    left, right = compute_extensions(ext_words, words_set, min_len, max_len)
    return build_rows(output_words, left, right, build_sort_order(), min_len, max_len)
