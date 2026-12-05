# -*- coding: utf-8 -*-
"""Модуль для поиска подстрок в строке."""

from typing import Union, Optional


def _find_all_occurrences(text: str, sub: str) -> list[int]:
    """Вспомогательная функция прямого поиска всех вхождений.
    
    Возвращает список индексов, где начинается подстрока.
    """
    results = []
    n = len(text)
    m = len(sub)
    
    if m == 0 or n < m:
        return results

    # Проходим по строке до момента, когда оставшаяся длина меньше подстроки
    for i in range(n - m + 1):
        # Проверяем совпадение символов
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
    """Ищет вхождения подстроки или списка подстрок в строке.

    :param string: Исходная строка для поиска.
    :param sub_string: Одна подстрока или список подстрок.
    :param case_sensitivity: Учитывать ли регистр (True - да, False - нет).
    :param method: 'first' - с начала, 'last' - с конца.
    :param count: Сколько первых вхождений найти (None - все).
    :return: Кортеж индексов, словарь с кортежами или None.
    """
    # Если регистр не важен, приводим все к нижнему регистру
    if not case_sensitivity:
        search_string = string.lower()
    else:
        search_string = string

    # Если передана одна подстрока, делаем из нее список для удобства
    is_single = isinstance(sub_string, str)
    sub_strings = [sub_string] if is_single else sub_string

    result_dict = {}

    for sub in sub_strings:
        search_sub = sub.lower() if not case_sensitivity else sub
        
        # Находим все индексы
        indices = _find_all_occurrences(search_string, search_sub)

        # Если нужен поиск с конца, просто разворачиваем список индексов
        if method == 'last':
            indices.reverse()

        # Если задан лимит (count), обрезаем список
        if count is not None:
            indices = indices[:count]

        result_dict[sub] = tuple(indices) if indices else None

    # Формируем ответ в зависимости от того, что просили найти (строку или список)
    if is_single:
        return result_dict[sub_string]

    return result_dict
