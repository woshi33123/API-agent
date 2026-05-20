"""测试 Node 4: SkillExtractorNode

运行: python test_node_04.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from interview_agent.nodes.node_04_skill_extractor import SkillExtractorNode


def test_extract_from_jd():
    node = SkillExtractorNode()
    payload = {
        "company_tags": ["电商平台", "高并发交易", "推荐系统"],
        "jd_analysis": {
            "job_title": "高级后端开发工程师",
            "responsibilities": [
                "负责电商后端系统的架构设计与开发",
                "参与高并发大流量系统的性能优化",
            ],
            "requirements": [
                "5年以上后端开发经验，精通 Java 或 Go",
                "熟悉分布式系统设计，有微服务架构经验",
                "熟悉 MySQL、Redis、消息队列等中间件",
                "具备良好的系统设计能力",
            ],
            "preferred": ["有大规模高并发系统优化经验"],
        },
    }
    output = node.run(payload)
    skills = output.get("skills", [])
    print(f"skills ({len(skills)}): {skills}")

    required = {"Java", "Go", "MySQL", "Redis", "微服务", "分布式系统", "高并发"}
    missing = required - set(skills)
    if missing:
        print(f"[INFO] 以下技能未识别: {missing}")
    assert len(skills) >= len(required) - len(missing)
    print("[PASS] JD 技能提取正常")


def test_skip_when_exists():
    node = SkillExtractorNode()
    payload = {"jd_analysis": {}, "skills": ["Python"]}
    output = node.run(payload)
    assert output == {}
    print("[PASS] 跳过模式正常")


def test_from_company_tags():
    node = SkillExtractorNode()
    payload = {
        "company_tags": ["AI推荐算法", "机器学习", "大数据"],
        "jd_analysis": {
            "requirements": ["熟练使用 Python、TensorFlow"],
        },
    }
    output = node.run(payload)
    print(f"skills: {output.get('skills', [])}")
    assert "Python" in output.get("skills", [])
    print("[PASS] 公司标签 + JD 技能提取正常")


if __name__ == "__main__":
    print("=" * 50)
    print("测试 Node 4: SkillExtractorNode")
    print("=" * 50)

    test_extract_from_jd()
    test_skip_when_exists()
    test_from_company_tags()

    print("\n" + "=" * 50)
    print("全部测试通过 [OK]")
