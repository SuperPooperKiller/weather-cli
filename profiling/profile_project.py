"""Профилирование weather-cli через cProfile и timeit."""
import cProfile
import contextlib
import io
import pstats
import random
import sys
import tempfile
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main as cli
from src.weathercli.factories import (create_celsius_to_fahrenheit,
                                      create_pressure_normalizer,
                                      create_rainfall_filter)

N = 100_000
MODES = {
    "process": ["--mode", "process", "--to-fahrenheit", "--reference", "50", "--min-mm", "10"],
    "analyze": ["--mode", "analyze", "--to-fahrenheit", "--reference", "50", "--min-mm", "10"],
    "stats":   ["--mode", "stats",   "--to-fahrenheit", "--reference", "50", "--min-mm", "10"],
}


def run_cli(argv):
    """Запускает main() без вывода в консоль."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return cli.main(argv)


def main() -> None:
    random.seed(42)
    tmp = Path(tempfile.mkdtemp())
    inp = tmp / "big.txt"
    inp.write_text("".join(f"{random.uniform(-20, 40):.1f}\n" for _ in range(N)), encoding="utf-8")
    out = tmp / "out.txt"

    print(f"=== Данные: {N} значений ===\n")
    print("=== 1. cProfile (топ-10 по cumulative) ===")
    for mode, extra in MODES.items():
        argv = ["-i", str(inp), "-o", str(out)] + extra
        pr = cProfile.Profile()
        pr.enable()
        code = run_cli(argv)
        pr.disable()
        pr.dump_stats(str(ROOT / "profiling" / f"{mode}.prof"))
        s = io.StringIO()
        st = pstats.Stats(pr, stream=s).sort_stats("cumulative")
        print(f"\n--- режим {mode} (код выхода {code}), всего {st.total_tt:.3f} с ---")
        st.print_stats(10)
        print(s.getvalue())

    print("=== 2. cProfile (топ-5 по tottime, режим process) ===")
    st = pstats.Stats(str(ROOT / "profiling" / "process.prof")).sort_stats("tottime")
    st.print_stats(5)

    print("=== 3. timeit: сравнение режимов (3 запуска, среднее) ===")
    for mode, extra in MODES.items():
        argv = ["-i", str(inp), "-o", str(out)] + extra
        t = timeit.timeit(lambda: run_cli(argv), number=3) / 3
        print(f"{mode:8s}: {t:.4f} с за запуск")

    print("\n=== 4. timeit: фабрики на 100 000 значений, 100 вызовов ===")
    data = [random.uniform(-20, 40) for _ in range(N)]
    for name, fn in [("celsius_to_fahrenheit", create_celsius_to_fahrenheit()),
                     ("pressure_normalizer", create_pressure_normalizer(50)),
                     ("rainfall_filter", create_rainfall_filter(10))]:
        t = timeit.timeit(lambda: fn(data), number=100)
        print(f"{name:22s}: {t:.4f} с / 100 вызовов")


if __name__ == "__main__":
    main()
