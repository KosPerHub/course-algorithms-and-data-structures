# -*- coding: utf-8 -*-
"""Модуль для поиска подстрок в строке."""

from typing import Union, Optional


def _find_all_occurrences(text: str, sub: str) -> list[int]:
    """Простой перебор (Brute Force) для поиска всех вхождений.
    
    Возвращает список индексов, где начинается подстрока.
    """
    results = []
    n = len(text)
    m = len(sub)
    
    if m == 0 or n < m:
        return results

    # Идем до конца минус длина подстроки, чтобы не выйти за границы
    for i in range(n - m + 1):
        # Сравниваем символы по очереди
        match = True
        for j in range(m):
            if text[i + j] != sub[j]:
                match = False
                break
        if match:
            results.append(i)
            
    return results


def search(
    string: str,
    sub_string: Union[str, list[str]],
    case_sensitivity: bool = False,
    method: str = 'first',
    count: Optional[int] = None
) -> Optional[Union[tuple[int, ...], dict[str, tuple[int, ...]]]]:
    """Ищет подстроку (или несколько) в строке.
    
    string - текст, где ищем.
    sub_string - что ищем (строка или список).
    case_sensitivity - если True, то регистр важен.
    method - 'first' (с начала) или 'last' (с конца).
    count - сколько вхождений вернуть (None - все).
    """
    # Если регистр не важен, переводим в нижний
    if not case_sensitivity:
        search_string = string.lower()
    else:
        search_string = string

    # Приводим все к списку, чтобы код ниже был одинаковым
    is_single = isinstance(sub_string, str)
    sub_strings = [sub_string] if is_single else sub_string

    result_dict = {}

    for sub in sub_strings:
        # Тоже переводим в нижний регистр, если нужно
        search_sub = sub.lower() if not case_sensitivity else sub
        
        # Ищем все совпадения
        indices = _find_all_occurrences(search_string, search_sub)

        # Если ищем с конца, просто переворачиваем список
        if method == 'last':
            indices.reverse()

        # Ограничиваем количество, если задано
        if count is not None:
            indices = indices[:count]

        result_dict[sub] = tuple(indices) if indices else None

    # Возвращаем то, что просили: одно значение или словарь
    if is_single:
        return result_dict[sub_string]

    return result_dict
