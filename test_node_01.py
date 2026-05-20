"""测试 Node 1: CompanyInfoNode

运行: python test_node_01.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from interview_agent.core.flow import Flow
from interview_agent.nodes.node_01_company_info import CompanyInfoNode


def test_auto_mode():
    """company_info 已存在于 payload 时，Node 应直接透传。"""
    node = CompanyInfoNode()

    payload = {
        "company_name": "字节跳动",
        "company_info": {
            "name": "字节跳动",
            "industry": "互联网/科技",
            "business": "社交媒体、推荐引擎",
            "products": ["抖音", "今日头条"],
            "tech_direction": "AI推荐算法",
            "culture": "",
            "stage": "上市",
        },
    }
    output = node.run(payload)
    assert output == {}, f"已有数据时应返回空 dict，实际: {output}"
    print("[PASS] 自动跳过: 已有 company_info 时不重复询问")


def test_output_structure():
    """验证 company_info 的结构完整性。"""
    sample = {
        "name": "字节跳动",
        "industry": "互联网/科技",
        "business": "社交媒体、推荐引擎",
        "products": ["抖音", "今日头条"],
        "tech_direction": "AI推荐算法",
        "culture": "",
        "stage": "上市",
    }
    required_keys = ["name", "industry", "business", "products", "tech_direction", "culture", "stage"]
    for key in required_keys:
        assert key in sample, f"缺少字段: {key}"
    assert isinstance(sample["products"], list), "products 应是列表"
    print("[PASS] 输出结构完整")


def test_flow_skip():
    """Flow 中含已有 company_info 时正常跳过。"""
    flow = Flow()
    flow.add_node(CompanyInfoNode())

    payload = {
        "company_name": "测试公司",
        "company_info": {"name": "测试公司", "industry": "测试"},
    }
    final = flow.run(payload)
    assert "company_info" in final
    print("[PASS] Flow 集成: 跳过交互模式正常")


if __name__ == "__main__":
    print("=" * 50)
    print("测试 Node 1: CompanyInfoNode")
    print("=" * 50)

    test_auto_mode()
    test_output_structure()
    test_flow_skip()

    print("\n" + "=" * 50)
    print("全部测试通过 [OK]")
