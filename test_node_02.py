"""测试 Node 2: CompanyTechExtractorNode

运行: python test_node_02.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from interview_agent.core.flow import Flow
from interview_agent.nodes.node_02_company_tech import CompanyTechExtractorNode


def test_extract_tech_tags():
    """从公司信息中提取技术标签。"""
    node = CompanyTechExtractorNode()

    payload = {
        "company_info": {
            "name": "字节跳动",
            "industry": "互联网/科技",
            "business": "社交媒体、推荐引擎",
            "products": ["抖音", "今日头条"],
            "tech_direction": "AI推荐算法",
        }
    }

    output = node.run(payload)
    tags = output.get("company_tags", [])

    print(f"company_tags: {tags}")
    assert len(tags) > 0, "应提取至少一个标签"
    assert "短视频平台" in tags, "应识别出 短视频平台"
    assert "推荐系统" in tags, "应识别出 推荐系统"
    print("[PASS] 技术标签提取正常")


def test_skip_when_exists():
    """已有 company_tags 时跳过。"""
    node = CompanyTechExtractorNode()
    payload = {
        "company_info": {"name": "test"},
        "company_tags": ["已有标签"],
    }
    output = node.run(payload)
    assert output == {}, "已有标签应返回空"
    print("[PASS] 跳过模式正常")


def test_ecommerce():
    """电商类公司标签测试。"""
    node = CompanyTechExtractorNode()
    payload = {
        "company_info": {
            "name": "阿里巴巴",
            "industry": "电商",
            "business": "电子商务、云计算",
            "products": ["淘宝", "天猫"],
            "tech_direction": "电商平台、云计算",
        }
    }
    output = node.run(payload)
    tags = output.get("company_tags", [])
    print(f"电商 tags: {tags}")
    assert "电商平台" in tags
    assert "推荐系统" in tags
    print("[PASS] 电商类标签正常")


if __name__ == "__main__":
    print("=" * 50)
    print("测试 Node 2: CompanyTechExtractorNode")
    print("=" * 50)

    test_extract_tech_tags()
    test_skip_when_exists()
    test_ecommerce()

    print("\n" + "=" * 50)
    print("全部测试通过 [OK]")
