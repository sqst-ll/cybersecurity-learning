"""加载规则参数，拒绝拼错的参数和无效阈值。"""

import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    failure_threshold: int = 5
    failure_window_seconds: int = 300
    success_window_seconds: int = 600
    scan_threshold: int = 10
    scan_window_seconds: int = 60

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            if type(value) is not int or value <= 0:
                raise ValueError(f"配置 {name} 必须是正整数")
        if self.scan_threshold < 2:
            raise ValueError("scan_threshold 至少为 2")
        if self.success_window_seconds < self.failure_window_seconds:
            raise ValueError("success_window_seconds 不能小于 failure_window_seconds")

    @classmethod
    def load(cls, path: Path | None) -> "Settings":
        if path is None:
            return cls()
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("配置文件必须是 JSON 对象")
        unknown = data.keys() - {field.name for field in fields(cls)}
        if unknown:
            raise ValueError(f"未知配置项：{', '.join(sorted(unknown))}")
        return cls(**data)
