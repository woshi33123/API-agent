"""全流程集成测试: Flow 串联所有 6 个 Node

运行: python test_full_pipeline.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from interview_agent.core.flow import Flow
from interview_agent.nodes.node_01_company_info import CompanyInfoNode
from interview_agent.nodes.node_02_company_tech import CompanyTechExtractorNode
from interview_agent.nodes.node_03_jd_analyzer import JDAnalyzerNode
from interview_agent.nodes.node_04_skill_extractor import SkillExtractorNode
from interview_agent.nodes.node_05_question_generator import QuestionGeneratorNode
from interview_agent.nodes.node_06_answer_generator import AnswerGeneratorNode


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


def test_full_pipeline():
    """完整的 Flow 测试：从公司名和 JD 到最终的 questions + answers。"""

    flow = Flow()
    flow.add_node(CompanyInfoNode())
    flow.add_node(CompanyTechExtractorNode())
    flow.add_node(JDAnalyzerNode())
    flow.add_node(SkillExtractorNode())
    flow.add_node(QuestionGeneratorNode())
    flow.add_node(AnswerGeneratorNode())

    initial_payload = {
        "company_name": "字节跳动",
        "company_info": {
            "name": "字节跳动",
            "industry": "互联网/科技",
            "business": "社交媒体、电商、推荐引擎",
            "products": ["抖音", "今日头条", "抖音电商"],
            "tech_direction": "AI推荐算法、电商平台",
            "culture": "追求极致、始终创业",
            "stage": "上市",
        },
        "raw_jd": SAMPLE_JD,
    }

    print("=" * 60)
    print("全流程集成测试")
    print("=" * 60)

    final = flow.run(initial_payload)

    # 验证所有字段
    assert "company_tags" in final, "缺少 company_tags"
    assert "jd_analysis" in final, "缺少 jd_analysis"
    assert "skills" in final, "缺少 skills"
    assert "questions" in final, "缺少 questions"
    assert "answers" in final, "缺少 answers"

    print(f"\n{'='*60}")
    print("最终结果汇总:")
    print(f"{'='*60}")
    print(f"\ncompany_tags ({len(final['company_tags'])}): {final['company_tags']}")
    print(f"\njd_analysis:")
    print(f"  job_title: {final['jd_analysis']['job_title']}")
    print(f"  requirements: {len(final['jd_analysis']['requirements'])} 条")
    print(f"  experience: {final['jd_analysis']['experience_level']}")
    print(f"  education: {final['jd_analysis']['education']}")
    print(f"\nskills ({len(final['skills'])}): {final['skills']}")
    print(f"\nquestions ({len(final['questions'])}):")
    for i, q in enumerate(final["questions"], 1):
        print(f"  {i}. [{q['category']}] {q['question'][:50]}...")
    print(f"\nanswers ({len(final['answers'])}): 全部就绪")

    # 断言
    assert len(final["company_tags"]) > 0, "应有公司标签"
    assert len(final["jd_analysis"]["requirements"]) > 0, "应有 JD 要求"
    assert len(final["skills"]) > 0, "应有技能列表"
    assert len(final["questions"]) >= 8, f"应有至少 8 题，实际 {len(final['questions'])}"
    assert len(final["answers"]) == len(final["questions"]), "questions 和 answers 数量应一致"

    print(f"\n{'='*60}")
    print("全流程集成测试通过 [OK]")
    print(f"{'='*60}")

    return final


def test_flow_custom_order():
    """验证 Flow 可以灵活排列 Node。"""

    # 只运行 公司信息 → 技术标签 → 技能提取
    flow = Flow()
    flow.add_node(CompanyInfoNode())
    flow.add_node(CompanyTechExtractorNode())

    payload = {
        "company_name": "测试",
        "company_info": {
            "name": "测试公司",
            "industry": "金融科技",
            "tech_direction": "AI风控",
        },
    }
    result = flow.run(payload)
    assert "company_tags" in result
    assert len(result["company_tags"]) > 0
    print(f"\n[PASS] Flow 自定义顺序执行正常: {flow.node_names}")

    # 验证节点名称列表
    assert flow.node_names == ["公司信息采集", "公司技术方向提取"]
    assert flow.node_count == 2
    print("[PASS] Flow 元信息正常")

    return result


if __name__ == "__main__":
    test_full_pipeline()

    print("\n" + "=" * 60)
    print("Flow 灵活性测试")
    print("=" * 60)
    test_flow_custom_order()

    print("\n" + "=" * 60)
    print("全部集成测试通过 [OK]")
