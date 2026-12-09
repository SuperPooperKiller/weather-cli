"""weathercli — пакет для обработки показаний метеостанции."""
__version__ = "1.0.0"

from .analyzers import WeatherReport
from .pipeline import WeatherPipeline

__all__ = ["WeatherReport", "WeatherPipeline", "__version__"]

