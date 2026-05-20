"""测试 Node 3: JDAnalyzerNode

运行: python test_node_03.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from interview_agent.nodes.node_03_jd_analyzer import JDAnalyzerNode

SAMPLE_JD = """高级后端开发工程师 - 抖音电商

岗位职责：
1. 负责抖音电商后端系统的架构设计与开发
2. 参与高并发大流量系统的性能优化
3. 与产品、前端团队协作，推动项目落地
4. 参与技术方案评审和代码 Review

任职要求：
1. 本科及以上学历，计算机相关专业
2. 5年以上后端开发经验，精通 Java 或 Go
3. 熟悉分布式系统设计，有微服务架构经验
4. 熟悉 MySQL、Redis、消息队列等中间件
5. 具备良好的系统设计能力和问题排查能力

加分项：
1. 有电商/交易系统开发经验
2. 有大规模高并发系统优化经验
3. 开源项目贡献者优先"""


def test_parse_full_jd():
    node = JDAnalyzerNode()
    payload = {"raw_jd": SAMPLE_JD}
    output = node.run(payload)
    analysis = output.get("jd_analysis", {})

    print(f"job_title: {analysis.get('job_title')}")
    print(f"responsibilities ({len(analysis.get('responsibilities', []))}):")
    for r in analysis.get("responsibilities", []):
        print(f"  - {r[:40]}...")
    print(f"requirements ({len(analysis.get('requirements', []))}):")
    for r in analysis.get("requirements", []):
        print(f"  - {r[:40]}...")
    print(f"experience_level: {analysis.get('experience_level')}")
    print(f"education: {analysis.get('education')}")
    print(f"preferred ({len(analysis.get('preferred', []))}): {analysis.get('preferred')}")

    assert len(analysis["responsibilities"]) > 0
    assert len(analysis["requirements"]) > 0
    assert analysis["experience_level"] == "5年以上"
    assert "本科" in analysis["education"]
    print("[PASS] 完整 JD 解析正常")


def test_skip_when_exists():
    node = JDAnalyzerNode()
    payload = {"raw_jd": "test", "jd_analysis": {"job_title": "existed"}}
    output = node.run(payload)
    assert output == {}
    print("[PASS] 跳过模式正常")


def test_minimal_jd():
    node = JDAnalyzerNode()
    payload = {"raw_jd": "招聘 Python 开发\n岗位职责：写代码\n任职要求：会 Python"}
    output = node.run(payload)
    analysis = output.get("jd_analysis", {})
    assert len(analysis["responsibilities"]) > 0
    assert len(analysis["requirements"]) > 0
    print(f"minimal JD: {analysis}")
    print("[PASS] 简短 JD 解析正常")


if __name__ == "__main__":
    print("=" * 50)
    print("测试 Node 3: JDAnalyzerNode")
    print("=" * 50)

    test_parse_full_jd()
    test_skip_when_exists()
    test_minimal_jd()

    print("\n" + "=" * 50)
    print("全部测试通过 [OK]")
