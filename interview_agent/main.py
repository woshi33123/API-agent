"""CLI 入口 - 面试准备 Agent

运行:
  python -m interview_agent.main                     # 交互模式
  python -m interview_agent.main "字节跳动"           # 一步模式
  python -m interview_agent.main "字节跳动" -j jd.txt -r resume.txt  # 含 JD 和简历
"""

import os
import sys
import json
from typing import Optional

from .core.flow import Flow
from .nodes.node_01_company_info import CompanyInfoNode
from .nodes.node_02_company_tech import CompanyTechExtractorNode
from .nodes.node_03_jd_analyzer import JDAnalyzerNode
from .nodes.node_04_skill_extractor import SkillExtractorNode
from .nodes.node_04_resume_parser import ResumeParserNode
from .nodes.node_05_question_generator import QuestionGeneratorNode
from .nodes.node_06_answer_generator import AnswerGeneratorNode


def build_default_flow() -> Flow:
    """构建默认的面试准备流程。"""
    flow = Flow()
    flow.add_node(CompanyInfoNode())
    flow.add_node(CompanyTechExtractorNode())
    flow.add_node(JDAnalyzerNode())
    flow.add_node(SkillExtractorNode())
    flow.add_node(ResumeParserNode())
    flow.add_node(QuestionGeneratorNode())
    flow.add_node(AnswerGeneratorNode())
    return flow


def print_report(result: dict) -> None:
    """格式化输出最终报告。"""
    sep = "=" * 60

    print(f"\n{sep}")
    print(f"  面 试 准 备 报 告")
    print(sep)

    # 1. 公司标签
    tags = result.get("company_tags", [])
    if tags:
        print(f"\n[公司标签]")
        print(f"  {' | '.join(tags)}")

    # 2. JD 分析
    jd = result.get("jd_analysis", {})
    if jd:
        print(f"\n[JD 分析]")
        print(f"  岗位: {jd.get('job_title', '-')}")
        print(f"  经验: {jd.get('experience_level', '-')}  |  学历: {jd.get('education', '-')}")
        for key, label in [("requirements", "任职要求"), ("responsibilities", "岗位职责"), ("preferred", "加分项")]:
            items = jd.get(key, [])
            if items:
                print(f"  {label}:")
                for item in items:
                    print(f"    - {item}")

    # 3. 技能
    skills = result.get("skills", [])
    if skills:
        print(f"\n[技能要求 ({len(skills)} 项)]")
        print(f"  {' | '.join(skills)}")

    # 3.5 简历信息
    resume = result.get("resume_analysis", {})
    if resume:
        parts = []
        if resume.get("major"):
            parts.append(f"专业: {resume['major']}")
        if resume.get("school"):
            parts.append(f"院校: {resume['school']}")
        if resume.get("degree"):
            parts.append(f"学历: {resume['degree']}")
        proj_count = len(resume.get("projects", []))
        exp_count = len(resume.get("experience", []))
        if proj_count:
            parts.append(f"项目: {proj_count} 项")
        if exp_count:
            parts.append(f"工作: {exp_count} 段")
        if parts:
            print(f"\n[简历信息]")
            print(f"  {' | '.join(parts)}")

    # 4. 面试题 & 回答
    questions = result.get("questions", [])
    answers = result.get("answers", [])

    if questions:
        print(f"\n{'─' * 60}")
        print(f"  面试题与回答建议 ({len(questions)} 题)")
        print(f"{'─' * 60}")

        for i, q in enumerate(questions, 1):
            cat = q.get("category", "")
            question = q.get("question", "")
            focus = q.get("focus", "")

            # 找对应的回答
            answer = next(
                (a for a in answers if a["question"] == question),
                None,
            )

            print(f"\n{'─' * 50}")
            print(f"  [{i}] [{cat}] {question}")
            if focus:
                print(f"  考察点: {focus}")

            if answer:
                suggested = answer.get("suggested_answer", "")
                if suggested:
                    print(f"  回答: {suggested[:120]}...")
                plus = answer.get("plus_points", "")
                if plus:
                    print(f"  加分: {plus}")
                mistakes = answer.get("common_mistakes", "")
                if mistakes:
                    print(f"  避免: {mistakes}")

    print(f"\n{sep}")
    print(f"  报告完毕")
    print(f"{sep}\n")


def interactive_mode():
    """交互式模式。"""
    flow = build_default_flow()

    print(f"\n{'=' * 60}")
    print(f"  面试准备 Agent")
    print(f"{'=' * 60}")
    print(f"  输入 'quit' 退出\n")

    while True:
        try:
            company = input("公司名称: ").strip()
            if company.lower() in ("quit", "exit", "q"):
                break
            if not company:
                continue

            jd_lines = []
            print("JD 文本（粘贴后输入空行结束）:")
            while True:
                line = input()
                if not line.strip():
                    break
                jd_lines.append(line)
            raw_jd = "\n".join(jd_lines)

            payload = {"company_name": company}
            if raw_jd.strip():
                payload["raw_jd"] = raw_jd

            # 简历路径（可选）
            resume_path = input("简历文件路径（可选，直接回车跳过）: ").strip()
            if resume_path:
                payload["resume_path"] = resume_path

            result = flow.run(payload)
            print_report(result)

        except KeyboardInterrupt:
            print("\n退出")
            break
        except Exception as e:
            print(f"\n错误: {e}")
            break


def one_shot_mode(company: str, jd_file: Optional[str] = None, resume_file: Optional[str] = None):
    """一步模式。"""
    flow = build_default_flow()

    payload = {"company_name": company}

    # 从文件读取 JD
    if jd_file:
        try:
            with open(jd_file, "r", encoding="utf-8") as f:
                payload["raw_jd"] = f.read()
        except FileNotFoundError:
            print(f"文件不存在: {jd_file}")
            sys.exit(1)

    # 简历文件
    if resume_file:
        if os.path.exists(resume_file):
            payload["resume_path"] = resume_file
        else:
            print(f"简历文件不存在: {resume_file}")
            sys.exit(1)

    result = flow.run(payload)
    print_report(result)

    # 也输出 JSON 到当前目录
    with open("interview_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"报告已保存到 interview_result.json")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="面试准备 Agent")
    parser.add_argument("company", nargs="?", help="公司名称")
    parser.add_argument("--jd", "-j", help="JD 文本文件路径")
    parser.add_argument("--resume", "-r", help="简历文件路径（.txt）")
    args = parser.parse_args()

    if args.company:
        one_shot_mode(args.company, args.jd, args.resume)
    else:
        interactive_mode()
