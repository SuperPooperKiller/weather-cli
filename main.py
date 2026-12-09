import argparse
import logging
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional

from src.weathercli import WeatherPipeline, WeatherReport, __version__
from src.weathercli.decorators import log_calls
from src.weathercli.logger import setup_logging
from src.weathercli.factories import (create_celsius_to_fahrenheit,
                                  create_pressure_normalizer,
                                  create_rainfall_filter)

ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / "data" / "app.log"
logger = logging.getLogger("weathercli.main")
EXIT_READ_ERROR = 1
EXIT_WRITE_ERROR = 2
EXIT_FORMAT_ERROR = 3

class CliError(Exception):
    """Штатная ошибка утилиты с кодом выхода."""

    def __init__(self, message: str, code: int) -> None:
        super().__init__(message)
        self.code = code


def build_transformers(args: argparse.Namespace) -> List[Callable]:
    """Собирает список преобразователей из фабрик по аргументам CLI."""
    transformers = []
    if args.to_fahrenheit:
        transformers.append(create_celsius_to_fahrenheit())
    if args.reference is not None:
        transformers.append(create_pressure_normalizer(args.reference))
    if args.min_mm is not None:
        transformers.append(create_rainfall_filter(args.min_mm))
    return transformers


def mode_process(data: List[float], args: argparse.Namespace) -> List[float]:
    """Собирает конвейер из фабрик по аргументам и применяет его."""
    transformers = build_transformers(args)
    if not transformers:
        logger.warning("фильтры не заданы, данные возвращены без изменений")
        return data
    return WeatherPipeline(transformers).process(data)


def mode_analyze(data: List[float], args: argparse.Namespace) -> List[float]:
    """Применяет преобразователи через анализатор и показывает историю."""
    report = WeatherReport(data)
    transformers = build_transformers(args)
    if not transformers:
        logger.warning("фильтры не заданы, данные возвращены без изменений")
    for transformer in transformers:
        report(log_calls(transformer))
    print(f"Размер данных: {len(report)}")
    print(f"История операций: {report.history()}")
    print(report)
    return report.data


def mode_stats(data: List[float], args: argparse.Namespace) -> List[float]:
    """Выводит сводную статистику по данным."""
    report = WeatherReport(data)
    for transformer in build_transformers(args):
        report(transformer)
    stats = report.stats()
    print(f"Количество значений: {stats['count']}")
    if stats["count"]:
        print(f"Диапазон: от {stats['min']} до {stats['max']}")
        print(f"Среднее: {stats['mean']:.2f}")
    print(f"Уникальных значений: {stats['unique']}")
    return report.data


MODES: Dict[str, Callable[[List[float], argparse.Namespace], List[float]]] = {
    "process": mode_process,
    "analyze": mode_analyze,
    "stats": mode_stats,
}

def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Обработка показаний метеостанции (список чисел).",
        epilog=("Примеры:\n"
                "  python main.py -i data/input.txt --mode process "
                "--to-fahrenheit -v\n"
                "  python main.py -i data/input.txt --mode analyze "
                "--min-mm 10\n"
                "  python main.py -i data/input.txt --mode stats"),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-i", "--input", required=True, type=str,
                        help="путь к входному файлу (.txt или .json)")
    parser.add_argument("-o", "--output", type=str, default=None,
                        help="путь к выходному файлу "
                             "(по умолчанию data/output.<расширение входа>)")
    parser.add_argument("-m", "--mode", type=str, default="process",
                        choices=sorted(MODES),
                        help="режим работы: process, analyze или stats")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод (уровень DEBUG в консоли)")
    parser.add_argument("--to-fahrenheit", action="store_true",
                        help="перевести значения из Цельсия в Фаренгейт")
    parser.add_argument("--reference", type=float, default=None,
                        help="эталонное давление, вычитается из значений")
    parser.add_argument("--min-mm", type=float, default=None,
                        help="оставить только значения не менее "
                             "указанного числа (мм осадков)")
    return parser.parse_args(argv)

def parse_data(text: str) -> List[float]:
    values = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            values.append(float(line))
        except ValueError:
            raise CliError(f"строка {number}: '{line}' не является числом", EXIT_FORMAT_ERROR)
    return values

def load_data(path: Path) -> List[float]:
    """Читает входной файл с проверкой всех ошибок."""
    if not path.exists():
        raise CliError(f"файл не найден: {path}", EXIT_READ_ERROR)
    if path.is_dir():
        raise CliError(f"путь указывает на папку, а не на файл: {path}",
                       EXIT_READ_ERROR)
    try:
        text = path.read_text(encoding="utf-8")
    except PermissionError:
        raise CliError(f"нет прав на чтение файла: {path}", EXIT_READ_ERROR)
    except UnicodeDecodeError:
        raise CliError(f"файл не в кодировке utf-8: {path}",
                       EXIT_FORMAT_ERROR)
    except OSError as exc:
        raise CliError(f"не удалось прочитать {path}: {exc}", EXIT_READ_ERROR)
    logger.info("Загружен файл: %s (%d символов)", path, len(text))
    if not text.strip():
        logger.warning("файл пуст: %s", path)
        return []
    return parse_data(text)

def save_data(path: Path, data: List[float]) -> None:
    """Записывает результат, создавая папку при необходимости."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        content = "".join(f"{value}\n" for value in data)
        path.write_text(content, encoding="utf-8")
    except OSError as exc:
        raise CliError(f"не удалось записать {path}: {exc}", EXIT_WRITE_ERROR)

def main(argv: Optional[List[str]] = None) -> int:
    """Точка входа: возвращает код выхода."""
    args = parse_args(argv)
    setup_logging(LOG_PATH, verbose=args.verbose)
    logger.info("Запуск weather-cli версии %s", __version__)
    logger.debug("Аргументы: %s", vars(args))
    input_path = Path(args.input)
    try:
        data = load_data(input_path)
        logger.info("Загружено значений: %d", len(data))
        result = MODES[args.mode](data, args)
        if args.mode == "process":
            if args.output:
                output_path = Path(args.output)
            else:
                suffix = input_path.suffix or ".txt"
                output_path = ROOT / "data" / f"output{suffix}"
            save_data(output_path, result)
            logger.info("Сохранён файл: %s (%d значений)", output_path, len(result))
            print(f"Результат сохранён: {output_path}")
    except CliError as exc:
        logger.error("%s", exc)
        return exc.code
    logger.info("Работа завершена успешно")
    return 0

if __name__ == "__main__":
    sys.exit(main())

