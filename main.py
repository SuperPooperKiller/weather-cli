import argparse
import sys
import functools
from pathlib import Path
from datetime import datetime
from typing import Callable, Dict, List, Optional

from src.weathercli import WeatherPipeline, WeatherReport, __version__
from src.weathercli.decorators import log_calls
from src.weathercli.factories import (create_celsius_to_fahrenheit,
                                  create_pressure_normalizer,
                                  create_rainfall_filter)

ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / "data" / "app.log"
EXIT_READ_ERROR = 1
EXIT_WRITE_ERROR = 2
EXIT_FORMAT_ERROR = 3

class CliError(Exception):
    """Штатная ошибка утилиты с кодом выхода."""

    def __init__(self, message: str, code: int) -> None:
        super().__init__(message)
        self.code = code


def write_log(level: str, message: str) -> None:
    """Дописывает строку в data/app.log."""
    line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] [{level}] {message}\n"
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open('data\\app.log', "a", encoding="utf-8") as file:
            file.write(line)
    except OSError as exc:
        print(f"Предупреждение: журнал недоступен: {exc}", file=sys.stderr)


def with_logging(transformer: Callable[[List[float]], List[float]]
                 ) -> Callable[[List[float]], List[float]]:
    """Оборачивает преобразователь записью в журнал объёма после шага."""
    @functools.wraps(transformer)
    def wrapper(data: List[float]) -> List[float]:
        result = transformer(data)
        write_log("INFO", f"Применён {transformer.__name__}: "
                          f"значений после шага {len(result)}")
        return result
    return wrapper


def warn(message: str) -> None:
    """Выводит предупреждение и пишет его в журнал."""
    print(f"Предупреждение: {message}", file=sys.stderr)
    write_log("WARNING", message)


def build_transformers(args: argparse.Namespace) -> List[Callable]:
    """Собирает список преобразователей из фабрик по аргументам CLI."""
    transformers = []
    if args.to_fahrenheit:
        transformers.append(create_celsius_to_fahrenheit())
    if args.reference is not None:
        transformers.append(create_pressure_normalizer(args.reference))
    if args.min_mm is not None:
        transformers.append(create_rainfall_filter(args.min_mm))
    return [with_logging(t) for t in transformers]


def mode_process(data: List[float], args: argparse.Namespace) -> List[float]:
    """Собирает конвейер из фабрик по аргументам и применяет его."""
    transformers = build_transformers(args)
    if not transformers:
        warn("фильтры не заданы, данные возвращены без изменений")
        return data
    return WeatherPipeline(transformers, verbose=args.verbose).process(data)


def mode_analyze(data: List[float], args: argparse.Namespace) -> List[float]:
    """Применяет преобразователи через анализатор и показывает историю."""
    report = WeatherReport(data)
    transformers = build_transformers(args)
    if not transformers:
        warn("фильтры не заданы, данные возвращены без изменений")
    for transformer in transformers:
        report(log_calls(transformer) if args.verbose else transformer)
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
                        help="подробный вывод шагов обработки")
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
    write_log("INFO", f"Загружен файл: {path} ({len(text)} символов)")
    if not text.strip():
        warn(f"файл пуст: {path}")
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
    write_log("INFO", f"Запуск weather-cli версии {__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")
    input_path = Path(args.input)
    try:
        data = load_data(input_path)
        write_log("INFO", f"Загружено значений: {len(data)}")
        result = MODES[args.mode](data, args)
        if args.mode == "process":
            if args.output:
                output_path = Path(args.output)
            else:
                suffix = input_path.suffix or ".txt"
                output_path = ROOT / "data" / f"output{suffix}"
            save_data(output_path, result)
            print(f"Результат сохранён: {output_path}")
            write_log("INFO", f"Сохранён файл: {output_path} "
                              f"({len(result)} значений)")
    except CliError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return exc.code
    write_log("INFO", "Работа завершена успешно")
    return 0

if __name__ == "__main__":
    sys.exit(main())

