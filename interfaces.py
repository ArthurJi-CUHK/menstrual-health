"""Data and calling interfaces for nightly wearable summaries."""
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Mapping, Protocol, Sequence, TextIO

FIELDS = ("heart_rate_bpm", "hrv_ms", "spo2_percent", "sleep_minutes",
          "sleep_score", "temp_offset")

@dataclass(frozen=True)
class Night:
    day: date
    measures: Mapping[str, float | None]

def read_nights(source: TextIO) -> list[Night]:
    """Read one series. Keep blank measurements missing and reject duplicate dates."""
    rows = csv.DictReader(source)
    missing = {"date", *FIELDS}.difference(rows.fieldnames or ())
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    nights = []
    seen = set()
    for row in rows:
        day = date.fromisoformat(row["date"])
        if day in seen:
            raise ValueError(f"More than one summary for {day}")
        seen.add(day)
        values = {name: float(row[name]) if row[name].strip() else None for name in FIELDS}
        nights.append(Night(day, values))
    return sorted(nights, key=lambda night: night.day)

def history(nights: Sequence[Night], cutoff: date) -> list[Night]:
    """Select observations from the 28 calendar days before the cut-off."""
    start = cutoff - timedelta(days=28)
    return [night for night in nights if start <= night.day < cutoff]

class ResearchModel(Protocol):
    def predict(self, nights: Sequence[Night]) -> Mapping[str, Sequence[float]]:
        """Return scores for the endpoints and horizons specified by the model."""
        ...

def predict(model: ResearchModel, nights: Sequence[Night]) -> Mapping[str, Sequence[float]]:
    return model.predict(nights)
