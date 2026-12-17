# ЛР 12. Покрытие кода weathercli

Вариант 14, Closure_4. Покрытие пакета src/weathercli составило 82% (107 из 130 исполняемых строк).

## Условия измерения

В среде проверки не был установлен pytest. Все 28 сценариев выполнены. Данные фикстур и параметры переданы напрямую. Измерение выполнено с помощью coverage. Сбор тестов и запуск через pytest требуют отдельной проверки по командам из README.md.

## Вывод coverage report

```text
Name                                       Stmts   Miss  Cover
--------------------------------------------------------------
src/weathercli/__init__.py                     4      0   100%
src/weathercli/analyzers/__init__.py           2      0   100%
src/weathercli/analyzers/analyzer.py          22      0   100%
src/weathercli/decorators/__init__.py          2      0   100%
src/weathercli/decorators/tools.py            33      0   100%
src/weathercli/factories/__init__.py           2      0   100%
src/weathercli/factories/transformers.py      22      0   100%
src/weathercli/logger.py                      23     23     0%
src/weathercli/pipeline/__init__.py            2      0   100%
src/weathercli/pipeline/processor.py          18      0   100%
--------------------------------------------------------------
TOTAL                                        130     23    82%
```

## Анализ

Самое низкое покрытие у logger.py (0%). Все 23 пропущенные строки относятся к этому модулю. Тест декоратора log_calls перехватывает сообщения через стандартный модуль logging. Он не вызывает setup_logging, поэтому создание обработчиков консоли и файла, выбор уровня и настройка формата остаются непроверенными.

В остальных модулях пакета выполнены все исполняемые строки. Измерялось покрытие строк, поэтому результат не показывает, проверены ли все возможные сочетания входных данных.
