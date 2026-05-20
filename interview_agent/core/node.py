"""Node 基类。

所有业务节点继承 BaseNode，实现 run() 方法。
每个 Node 只做一件事，输入输出通过 payload 传递。
"""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseNode(ABC):
    """节点基类。"""

    @property
    @abstractmethod
    def name(self) -> str:
        """节点名称，用于日志和调试。"""
        ...

    @property
    def input_keys(self) -> list:
        """本节点依赖的 payload 字段列表（可选，用于校验）。"""
        return []

    @property
    def output_keys(self) -> list:
        """本节点输出的 payload 字段列表（可选，用于校验）。"""
        return []

    @abstractmethod
    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """执行节点逻辑。接收完整 payload，返回要合并到 payload 的数据。"""
        ...
