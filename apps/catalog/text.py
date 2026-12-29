"""Нормализация текста для поиска."""

_REPLACE = str.maketrans({"ё": "е", "‘": "", "’": "", "ʻ": "", "ʼ": "", "'": "", "`": ""})


def normalize(value):
    return " ".join(str(value or "").casefold().translate(_REPLACE).split())
