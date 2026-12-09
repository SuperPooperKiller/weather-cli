# weather-cli

Консольная утилита для обработки показаний метеостанции: читает список чисел из файла, применяет фильтры и преобразователи, показывает результат или статистику.

Вариант Л.Р. № 8: Closure_4, предметная область - показания метеостанции

Формат файла: `.txt`, потому что данные - плоский список

Параметры фильтрации/преобразования:
```
create_rainfall_filter(min_mm: float) → --min-mm (type=float)
create_pressure_normalizer(reference: float) → --reference (type=float)
```

## Структура проекта
```
weather-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   └── input.txt
├── src/
│   └── weathercli/
│       ├── __init__.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── examples/
    └── demo_usage.sh
```

## Установка и требования

Python 3.8 или новее, внешних библиотек нет.

```
git clone https://github.com/SuperPooperKiller/weather-cli.git
cd weather-cli
```

## Примеры запуска

```
python main.py --help
python main.py -i data/input.txt -o data/output.txt --mode process --to-fahrenheit --reference 50 --min-mm 10 -v
python main.py -i data/input.txt --mode analyze --to-fahrenheit --min-mm 60
python main.py -i data/input.txt --mode stats
python main.py -i data/input.txt --mode stats --min-mm 15
```

## Формат входного файла

По одному числу в строке:

```
22.5
18.0
25.1
30.2
15.4
19.9
27.3
0.0
-5.2
12.8
```

## Аргументы CLI

| Аргумент | Коротк. | Тип          | Обязательный | По умолчанию        | Назначение |
|---|---------|--------------|--------------|---------------------|---|
| `--input` | `-i`    | str          | да           | -                   | путь к входному файлу |
| `--output` | `-o`    | str          | нет          | `data/output.<ext>` | путь к выходному файлу |
| `--mode` | `-m`    | str, choices | нет          | `process`           | режим: `process`, `analyze`, `stats` |
| `--verbose` | `-v`    | флаг         | нет          | False               | подробный вывод |
| `--help` | `-h`    | -            | -            | -                   | справка |
| `--min-mm` | -       | float        | нет          | None                | оставить значения не менее N |
| `--reference` | -       | float        | нет          | None                | вычесть эталонное давление |
| `--to-fahrenheit` | -       | флаг         | нет          | False               | перевести °C в °F |

Режимы: `process` - конвейер, результат пишется в файл; `analyze` - класс-анализатор, показывает размер данных и историю операций; `stats` - сводная статистика.

Показатели `stats`: количество значений, минимум и максимум, среднее, число уникальных значений.

Если ни один фильтр не задан, выводится предупреждение и данные остаются без изменений.

## Запуск тестов

```
python -m unittest discover tests -v
```

Усаев Вячеслав, ИТ-1
