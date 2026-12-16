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
├── REPORT_DEBUGGING.md
├── REPORT_PROFILING.md
├── debug/
│   ├── closure_4_buggy.py
│   └── closure_4_fixed.py
├── profiling/
│   └── profile_project.py
├── data/
│   └── input.txt
├── src/
│   └── weathercli/
│       ├── __init__.py
│       ├── logger.py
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
│   ├── test_pipeline.py
│   └── test_edge_cases.py
└── examples/
    └── demo_usage.sh
```

## Установка и требования

Для работы утилиты нужен Python 3.8 или новее. Для тестирования нужны pytest и coverage.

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
| `--verbose` | `-v`    | флаг         | нет          | False               | уровень DEBUG в консоли |
| `--help` | `-h`    | -            | -            | -                   | справка |
| `--min-mm` | -       | float        | нет          | None                | оставить значения не менее N |
| `--reference` | -       | float        | нет          | None                | вычесть эталонное давление |
| `--to-fahrenheit` | -       | флаг         | нет          | False               | перевести °C в °F |

Режимы: `process` - конвейер, результат пишется в файл; `analyze` - класс-анализатор, показывает размер данных и историю операций; `stats` - сводная статистика.

Показатели `stats`: количество значений, минимум и максимум, среднее, число уникальных значений.

Если ни один фильтр не задан, выводится предупреждение и данные остаются без изменений.

## Логирование

Все сообщения идут через модуль `logging` (`src/weathercli/logger.py`, функция `setup_logging`). Вывод одновременно в консоль (stderr) и в файл `data/app.log` (режим дозаписи `a`). Формат: `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`.

| Уровень | Что пишется |
|---------|-------------|
| DEBUG | аргументы запуска, шаги конвейера, вызовы преобразователей (`log_calls`) |
| INFO | загрузка/сохранение файла, число значений, завершение работы |
| WARNING | пустой файл, не заданы фильтры |
| ERROR | ошибки чтения/записи/формата (с кодом выхода) |

Без `-v` в консоли видны INFO, WARNING, ERROR; с `-v` / `--verbose` — также DEBUG. В файл всегда пишется всё, включая DEBUG. Результаты работы режимов (`Размер данных`, статистика, `Результат сохранён`) выводятся через `print` в `main.py` как пользовательский вывод.

## Профилирование

```
# cProfile для CLI
python -m cProfile -s cumulative main.py -i data/input.txt --mode process --to-fahrenheit

# cProfile + timeit на большом наборе (100 000 значений), все три режима
python profiling/profile_project.py > profiling/results.txt

# timeit для отдельного фильтра
python -m timeit -s "from src.weathercli.factories import create_rainfall_filter; d=list(range(100000)); f=create_rainfall_filter(10)" "f(d)"
```

Результаты в `REPORT_PROFILING.md`.

## Тестирование

ЛР 12, вариант 14. Из корня проекта выполните команды

```bash
python -m pip install -r requirements.txt
pytest tests/ -v
```

В 28 сценариях проверяются фабрики преобразователей, декораторы, анализатор погоды, конвейер и обработка граничных случаев.

## Покрытие кода

```bash
coverage run -m pytest tests/ -v
coverage report
coverage html
```

Файл .coveragerc задаёт область измерения src/weathercli. При отдельном прогоне сценариев без pytest покрытие составило 82%. Подробности приведены в [отчёте](REPORT_COVERAGE.md). После выполнения команд HTML-отчёт доступен в htmlcov/index.html.

Усаев Вячеслав, ИТ-1
