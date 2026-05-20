"""Node 1: 获取公司基本信息。

输入:  company_name
输出:  company_info = {
         "name": "",
         "industry": "",
         "business": "",
         "products": [],
         "career_direction": "",
         "culture": "",
         "stage": ""
       }
"""

from typing import Any, Dict

from ..core.node import BaseNode


class CompanyInfoNode(BaseNode):
    """获取并结构化公司基本信息。"""

    @property
    def name(self) -> str:
        return "公司信息采集"

    @property
    def input_keys(self) -> list:
        return ["company_name"]

    @property
    def output_keys(self) -> list:
        return ["company_info"]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # 如果已有 company_info（来自上游的搜索 Node），直接透传
        if payload.get("company_info"):
            return {}

        company_name = payload.get("company_name", "")
        if not company_name:
            raise ValueError("payload 中缺少 company_name")

        print(f"\n  请输入 {company_name} 的已知信息（直接回车跳过）:")

        industry = input("  所处行业: ").strip()
        business = input("  主营业务: ").strip()
        tech = input(
            "  职业方向（输入编号或名称）:\n"
            "    1.后端开发 (Java/Go/Spring/微服务/MySQL/Redis)\n"
            "    2.前端开发 (React/Vue/JS/TS/HTML/CSS/工程化)\n"
            "    3.移动开发 (Android/iOS/Flutter/RN/Kotlin/Swift)\n"
            "    4.测试开发 (自动化/Selenium/pytest/CI-CD/性能测试)\n"
            "    5.运维/SRE (Docker/K8s/CI-CD/监控/Linux/云计算)\n"
            "    6.数据分析 (SQL/Python/Tableau/可视化/A-B测试)\n"
            "    7.数据开发 (Spark/Flink/Hadoop/Hive/数仓/ETL)\n"
            "    8.AI/算法 (机器学习/深度学习/大模型/NLP/CV)\n"
            "    9.产品经理 (需求分析/PRD/用户调研/原型设计/竞品)\n"
            "   10.项目管理 (Scrum/敏捷/JIRA/项目计划/风险管理)\n"
            "   11.设计 (UI/UX/Figma/设计系统/交互设计/用户研究)\n"
            "   12.安全 (网络安全/渗透测试/数据安全/Web安全)\n"
            "   13.嵌入式/IoT (嵌入式/C++/RTOS/Linux驱动/单片机)\n"
            "   14.架构师 (系统设计/分布式/微服务/高并发/技术选型)\n"
            "   15.技术管理 (团队管理/技术规划/代码审查/OKR/人才培养)\n"
            "   >>> "
        ).strip()
        products = input("  主要产品（逗号分隔）: ").strip()
        culture = input("  公司文化/价值观（可选）: ").strip()
        stage = input("  公司阶段（初创/上市/外企等）: ").strip()

        company_info = {
            "name": company_name,
            "industry": industry or "",
            "business": business or "",
            "products": [p.strip() for p in products.split(",") if p.strip()] if products else [],
            "career_direction": tech or "",
            "culture": culture or "",
            "stage": stage or "",
        }

        return {"company_info": company_info}
