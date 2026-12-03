# Электронный тематический словарь архангельских говоров

Интерактивный словарь диалектной лексики Архангельской области с возможностью поиска, фильтрации и визуализации на карте.

[🔗 Электронный тематический словарь архангельских говоров](https://arkhdialect.narfu.ru/)

## О проекте

Проект реализован в рамках гранта Российского научного фонда № 23-28-01380 «Тематический словарь архангельских говоров с электронной поддержкой».

Словарь содержит диалектную лексику, сгруппированную по тематическому принципу. Сейчас выделены категории:
- Одежда, обувь, головные уборы, украшения, ткани
- Жилые и хозяйственные постройки и их части
- Традиционные северные блюда и напитки

## Основной функционал

- Поиск слов по алфавиту и частичному совпадению
- Семантический поиск
- Семантическая навигация по понятиям, выделенным в толкованиях
- Фильтрация по:
    - тематическим подкатегориям
    - районам Архангельской области
    - частям речи
- Лексический атлас

## Скрипты

Пайплайн наполнения словаря — папка `scripts/` 

- `scripts/parse_dictionary.py` — парсер тома словаря: сырой текст → `json` (рубрики → леммы → грамматика → значения → примеры по районам → производные формы и перекрёстные ссылки). Пути задаются аргументами:
  ```bash
  venv/Scripts/python -X utf8 scripts/parse_dictionary.py [dicN_raw.txt] [parsed_dictionary_N.json]
  ```
 В конце печатает сводку и подозрительные строки для ручной проверки.
- `scripts/migrate_to_db.py` — заливает `json` в подготовленную `dialect.db`
  ```bash
  venv/Scripts/python -X utf8 scripts/migrate_to_db.py [parsed_dictionary_N.json]
  ```
  Скрипт дописывает записи и не очищает старые данные, поэтому перед повторной
  перезаливкой очистите словарные данные:
  ```bash
  venv/Scripts/python -X utf8 scripts/clear_dictionary_data.py
  venv/Scripts/python -X utf8 scripts/clear_dictionary_data.py --execute
  ```
  Первый запуск только покажет объём очистки. Второй удалит лексемы, формы,
  толкования, примеры, отношения и концепты, но сохранит таблицы и справочники
  `Region`, `Category`, `Subcategory`.
- `scripts/create_concept_tables.py` — создаёт таблицы графа понятий `Concept`/`Concept_Sense` в `dialect.db`.
- `scripts/filter_semantic_benchmark_labels.py` — отбирает строки из
  `utils/semantic_benchmark_labels.txt` по ключу `--word` и выводит их как
  элементы JSON-массива:
  ```bash
  venv/Scripts/python -X utf8 scripts/filter_semantic_benchmark_labels.py --word пирог
  ```
  Поиск не зависит от регистра. Другой исходный файл можно указать через
  `--file`.

Полный пересчёт после перезаливки словаря:
```bash
venv/Scripts/python -X utf8 scripts/clear_dictionary_data.py --execute
venv/Scripts/python -X utf8 scripts/parse_dictionary.py
venv/Scripts/python -X utf8 scripts/migrate_to_db.py
venv/Scripts/python scripts/create_concept_tables.py
venv/Scripts/python manage.py build_concepts
venv/Scripts/python -X utf8 utils/build_semantic_index.py
```
Индекс семантического поиска зависит от концептов, поэтому его надо собирать
после `build_concepts`.


/qdrant_storage - директория векторного хранилища,
/models - директория модели для семантического поиска,
/static/images - директория с картинками для карусели на главной странице 
— исключены из репозитория.
