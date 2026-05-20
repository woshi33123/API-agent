"""Flow 编排器。

按顺序执行节点列表，每个节点的输出合并到 payload 中传递给下一个节点。
"""

from typing import Any, Dict, List

from .node import BaseNode


class Flow:
    """节点编排器。"""

    def __init__(self):
        self._nodes: List[BaseNode] = []

    def add_node(self, node: BaseNode) -> "Flow":
        """添加一个节点到流程末尾。支持链式调用。"""
        self._nodes.append(node)
        return self

    def insert_node(self, index: int, node: BaseNode) -> "Flow":
        """在指定位置插入节点。"""
        self._nodes.insert(index, node)
        return self

    def remove_node(self, name: str) -> "Flow":
        """按名称移除节点。"""
        self._nodes = [n for n in self._nodes if n.name != name]
        return self

    def get_node(self, name: str) -> BaseNode:
        """按名称查找节点。"""
        for n in self._nodes:
            if n.name == name:
                return n
        raise KeyError(f"Node '{name}' not found")

    @property
    def node_count(self) -> int:
        return len(self._nodes)

    @property
    def node_names(self) -> List[str]:
        return [n.name for n in self._nodes]

    def run(self, initial_payload: Dict[str, Any]) -> Dict[str, Any]:
        """顺序执行所有节点，返回最终 payload。"""
        payload = dict(initial_payload)

        for i, node in enumerate(self._nodes):
            print(f"\n[{i+1}/{len(self._nodes)}] -> {node.name} ...", end=" ", flush=True)
            try:
                output = node.run(payload)
                if output:
                    payload.update(output)
                print("[OK]")
            except Exception as e:
                print(f"[FAIL] {e}")
                raise

        return payload
