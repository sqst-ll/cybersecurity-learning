"""统一的数据结构：其他模块通过它们交换数据。"""

from dataclasses import asdict, dataclass
from datetime import datetime


@dataclass(frozen=True)
class Event:
    id: int  # 输入文件中的行号，也是报告中的证据编号
    timestamp: datetime
    kind: str
    src_ip: str
    user: str = ""
    outcome: str = ""
    method: str = ""
    path: str = ""
    status: int | None = None

    def to_dict(self) -> dict:
        result = asdict(self)
        result["timestamp"] = self.timestamp.isoformat()
        return result


@dataclass(frozen=True)
class Alert:
    rule_id: str
    severity: str
    title: str
    src_ip: str
    subject: str
    first_seen: datetime
    last_seen: datetime
    evidence_ids: tuple[int, ...]
    explanation: str
    recommendation: str

    def to_dict(self) -> dict:
        result = asdict(self)
        result["first_seen"] = self.first_seen.isoformat()
        result["last_seen"] = self.last_seen.isoformat()
        result["evidence_ids"] = list(self.evidence_ids)
        return result
