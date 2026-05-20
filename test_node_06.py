"""测试 Node 6: AnswerGeneratorNode

运行: python test_node_06.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from interview_agent.nodes.node_06_answer_generator import AnswerGeneratorNode


def test_generate_answers():
    node = AnswerGeneratorNode()

    questions = [
        {"category": "技术基础", "question": "Java 中 HashMap 的工作原理", "focus": "哈希表"},
        {"category": "行为面试", "question": "请用 STAR 原则描述你解决过的一个技术难题", "focus": "问题解决"},
        {"category": "技术基础", "question": "一个题库里没有的问题", "focus": "未知"},
    ]

    payload = {"questions": questions}
    output = node.run(payload)
    answers = output.get("answers", [])

    assert len(answers) == 3, f"应返回 3 条回答，实际 {len(answers)}"

    for a in answers:
        print(f"\n  Q: {a['question'][:40]}...")
        print(f"  A: {a['suggested_answer'][:60]}...")
        assert "suggested_answer" in a
        assert "plus_points" in a
        assert "common_mistakes" in a

    # 题库中的问题应有具体回答
    assert "HashMap 基于数组" in answers[0]["suggested_answer"]
    # 非题库问题使用通用回答
    assert "实际项目经验" in answers[2]["suggested_answer"]

    print("\n[PASS] 回答生成正常：题库匹配 + 通用降级")


def test_skip_when_exists():
    node = AnswerGeneratorNode()
    payload = {"questions": [{"question": "test"}], "answers": [{"a": "existing"}]}
    output = node.run(payload)
    assert output == {}
    print("[PASS] 跳过模式正常")


if __name__ == "__main__":
    print("=" * 50)
    print("测试 Node 6: AnswerGeneratorNode")
    print("=" * 50)

    test_generate_answers()
    test_skip_when_exists()

    print("\n" + "=" * 50)
    print("全部测试通过 [OK]")
