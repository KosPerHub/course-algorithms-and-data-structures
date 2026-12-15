# -*- coding: utf-8 -*-

from typing import Union, Optional

def _prefix_function(sub: str) -> list[int]:
    """Считает префикс-функцию для подстроки."""
    m = len(sub)
    pi = [0] * m
    k = 0

    for i in range(1, m):
        while k > 0 and sub[k] != sub[i]:
            k = pi[k - 1]
        if sub[k] == sub[i]:
            k += 1
        pi[i] = k

    return pi


def _find_all_occurrences(text: str, sub: str) -> list[int]:
    """Ищет все вхождения подстроки в текст через КМП."""
    results = []
    n = len(text)
    m = len(sub)

    if m == 0 or n < m:
        return results

    pi = _prefix_function(sub)
    k = 0  # сколько символов подстроки уже совпало

    for i in range(n):
        while k > 0 and text[i] != sub[k]:
            k = pi[k - 1]
        if text[i] == sub[k]:
            k += 1
        if k == m:
            results.append(i - m + 1)
            k = pi[k - 1]  # сдвигаемся, чтобы искать дальше

    return results


def search(
    string: str,
    sub_string: Union[str, list[str]],
    case_sensitivity: bool = False,
    method: str = 'first',
    count: Optional[int] = None
) -> Optional[Union[tuple[int, ...], dict[str, tuple[int, ...]]]]:
    """Ищет подстроку или несколько подстрок в строке."""
    # регистр не важен -> всё в нижний
    if not case_sensitivity:
        search_string = string.lower()
    else:
        search_string = string

    # одна подстрока -> оборачиваем в список
    is_single = isinstance(sub_string, str)
    sub_strings = [sub_string] if is_single else sub_string

    result_dict = {}

    for sub in sub_strings:
        search_sub = sub.lower() if not case_sensitivity else sub

        # находим все вхождения через КМП
        indices = _find_all_occurrences(search_string, search_sub)

        # нужен поиск с конца -> просто переворачиваем
        if method == 'last':
            indices.reverse()

        # если есть лимит, обрезаем
        if count is not None:
            indices = indices[:count]

        result_dict[sub] = tuple(indices) if indices else None

    # возвращаем как просили: одно значение или словарь
    if is_single:
        return result_dict[sub_string]

    return result_dict
