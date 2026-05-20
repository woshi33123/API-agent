"""测试 Node 5: QuestionGeneratorNode

运行: python test_node_05.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from interview_agent.nodes.node_05_question_generator import QuestionGeneratorNode


def test_generate_from_skills():
    node = QuestionGeneratorNode()
    payload = {
        "skills": ["Java", "MySQL", "Redis", "微服务", "分布式系统"],
    }
    output = node.run(payload)
    questions = output.get("questions", [])

    print(f"共生成 {len(questions)} 道题:")
    for q in questions:
        print(f"  [{q['category']}] {q['question'][:50]}...")

    assert len(questions) >= 8, f"应生成至少 8 题，实际 {len(questions)}"
    categories = [q["category"] for q in questions]
    assert "技术基础" in categories
    assert "行为面试" in categories
    print("[PASS] 技术题+行为题生成正常")


def test_system_design_included():
    """含架构类技能时应有系统设计题。"""
    node = QuestionGeneratorNode()
    payload = {"skills": ["Java", "分布式系统", "高并发"]}
    output = node.run(payload)
    cats = [q["category"] for q in output.get("questions", [])]
    assert "系统设计" in cats
    print(f"[PASS] 系统设计题已包含: {cats}")


def test_skip_when_exists():
    node = QuestionGeneratorNode()
    payload = {"skills": ["Python"], "questions": [{"q": "test"}]}
    output = node.run(payload)
    assert output == {}
    print("[PASS] 跳过模式正常")


if __name__ == "__main__":
    print("=" * 50)
    print("测试 Node 5: QuestionGeneratorNode")
    print("=" * 50)

    test_generate_from_skills()
    test_system_design_included()
    test_skip_when_exists()

    print("\n" + "=" * 50)
    print("全部测试通过 [OK]")
