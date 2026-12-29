"""本地 JSON 日志存储与导入校验。"""

import json
import math
import os
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


SCHEMA_VERSION = 1
MODES = {"FM", "AM"}
REQUIRED_FIELDS = {
    "id",
    "frequency_mhz",
    "timestamp",
    "signal_strength",
    "callsign",
    "notes",
    "location",
    "mode",
}


class StorageError(Exception):
    """本地日志读写或校验失败。"""


def default_data_path() -> Path:
    """返回当前 Windows 用户的数据文件路径。"""
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        base = str(Path.home() / "AppData" / "Local")
    return Path(base) / "DouyaFreqLog" / "logs.json"


def validate_entry(entry: Any, index: int = 0) -> Dict[str, Any]:
    """校验并规范化单条守听记录。"""
    label = "第 {} 条记录".format(index + 1)
    if not isinstance(entry, dict):
        raise StorageError("{}必须是对象。".format(label))
    missing = REQUIRED_FIELDS.difference(entry)
    if missing:
        raise StorageError("{}缺少字段：{}。".format(label, "、".join(sorted(missing))))

    record_id = entry["id"]
    if not isinstance(record_id, str) or not record_id.strip():
        raise StorageError("{}的记录编号无效。".format(label))

    frequency = entry["frequency_mhz"]
    if isinstance(frequency, bool) or not isinstance(frequency, (int, float)):
        raise StorageError("{}的频率必须是数字。".format(label))
    try:
        numeric_frequency = float(frequency)
    except (OverflowError, ValueError):
        raise StorageError("{}的频率必须是有效的正数。".format(label))
    if not math.isfinite(numeric_frequency) or numeric_frequency <= 0:
        raise StorageError("{}的频率必须是有效的正数。".format(label))

    timestamp = entry["timestamp"]
    if not isinstance(timestamp, str) or not timestamp.strip():
        raise StorageError("{}的日期时间无效。".format(label))
    try:
        datetime.fromisoformat(timestamp)
    except ValueError:
        raise StorageError("{}的日期时间格式无效。".format(label))

    strength = entry["signal_strength"]
    if isinstance(strength, bool) or not isinstance(strength, int) or not 1 <= strength <= 5:
        raise StorageError("{}的信号强度必须为 1 至 5。".format(label))

    for field in ("callsign", "notes", "location"):
        if not isinstance(entry[field], str):
            raise StorageError("{}的{}必须是文本。".format(label, field))

    mode = entry["mode"]
    if not isinstance(mode, str) or mode not in MODES:
        raise StorageError("{}的模式必须是 FM 或 AM。".format(label))

    return {
        "id": record_id.strip(),
        "frequency_mhz": numeric_frequency,
        "timestamp": timestamp,
        "signal_strength": strength,
        "callsign": entry["callsign"].strip(),
        "notes": entry["notes"].strip(),
        "location": entry["location"].strip(),
        "mode": mode,
    }


def validate_entries(entries: Any) -> List[Dict[str, Any]]:
    """校验记录列表，并拒绝重复编号。"""
    if not isinstance(entries, list):
        raise StorageError("日志记录必须是列表。")
    clean = [validate_entry(entry, index) for index, entry in enumerate(entries)]
    identifiers = [entry["id"] for entry in clean]
    if len(set(identifiers)) != len(identifiers):
        raise StorageError("日志中存在重复记录编号。")
    return clean


class JsonLogStorage:
    """使用 UTF-8 JSON 和原子替换保存日志。"""

    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = Path(path) if path is not None else default_data_path()

    @staticmethod
    def new_entry_id() -> str:
        return str(uuid.uuid4())

    def load(self) -> List[Dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            with self.path.open("r", encoding="utf-8") as file:
                payload = json.load(file)
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise StorageError("无法读取日志文件：{}".format(error))
        return validate_entries(self._extract_entries(payload))

    @staticmethod
    def _extract_entries(payload: Any) -> Any:
        if not isinstance(payload, dict):
            raise StorageError("JSON 文件结构无效，应为日志对象。")
        if payload.get("app") != "douya-freq-log":
            raise StorageError("这不是 douya-freq-log 导出的日志文件。")
        if payload.get("schema_version") != SCHEMA_VERSION:
            raise StorageError("日志文件版本不受支持。")
        if "entries" not in payload:
            raise StorageError("日志文件缺少 entries 字段。")
        return payload["entries"]

    def save(self, entries: Any) -> None:
        clean = validate_entries(entries)
        payload = {
            "app": "douya-freq-log",
            "schema_version": SCHEMA_VERSION,
            "entries": clean,
        }
        temporary_path = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=str(self.path.parent),
                prefix=self.path.name + ".",
                suffix=".tmp",
                delete=False,
            ) as file:
                temporary_path = Path(file.name)
                json.dump(payload, file, ensure_ascii=False, indent=2)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(str(temporary_path), str(self.path))
        except (OSError, TypeError, ValueError) as error:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass
            raise StorageError("无法保存日志文件：{}".format(error))

    @classmethod
    def read_import_file(cls, path: Path) -> List[Dict[str, Any]]:
        try:
            with Path(path).open("r", encoding="utf-8") as file:
                payload = json.load(file)
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise StorageError("无法导入 JSON 文件：{}".format(error))
        return validate_entries(cls._extract_entries(payload))
