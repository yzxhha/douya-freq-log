"""守听日志统计与热图数据整理。"""

from collections import Counter, defaultdict
from datetime import datetime
from typing import Any, Dict, List


def summarize(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    counts = Counter("{:.3f}".format(float(entry["frequency_mhz"])) for entry in entries)
    active_frequency = None
    if counts:
        active_frequency = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]
    return {"total_logs": len(entries), "most_active_frequency": active_frequency, "frequency_counts": dict(counts)}


def heatmap(entries: List[Dict[str, Any]], max_frequencies: int = 8, max_days: int = 14) -> Dict[str, Any]:
    """按频率和日期计算每格平均信号强度。"""
    frequency_counts = Counter("{:.3f}".format(float(item["frequency_mhz"])) for item in entries)
    frequencies = [item[0] for item in sorted(frequency_counts.items(), key=lambda item: (-item[1], item[0]))[:max_frequencies]]
    days = sorted({datetime.fromisoformat(item["timestamp"]).date().isoformat() for item in entries})[-max_days:]
    values = defaultdict(list)
    for item in entries:
        frequency = "{:.3f}".format(float(item["frequency_mhz"]))
        day = datetime.fromisoformat(item["timestamp"]).date().isoformat()
        if frequency in frequencies and day in days:
            values[(frequency, day)].append(item["signal_strength"])
    cells = {}
    for frequency in frequencies:
        for day in days:
            samples = values.get((frequency, day), [])
            cells[frequency + "|" + day] = sum(samples) / len(samples) if samples else 0
    return {"frequencies": frequencies, "days": days, "cells": cells}
