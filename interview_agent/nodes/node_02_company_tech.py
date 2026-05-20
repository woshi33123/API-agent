"""Node 2: 提取公司职业方向标签。

输入:  company_info = { name, industry, business, products, career_direction, ... }
输出:  company_tags = ["后端开发", "Java", "Spring Boot", "分布式系统"]
"""

from typing import Any, Dict, List

from ..core.node import BaseNode

# 行业/业务 → 技术标签映射
INDUSTRY_TAGS = {
    "电商": ["电商平台", "高并发交易", "推荐系统"],
    "金融": ["金融科技", "风控系统", "数据分析"],
    "社交": ["社交平台", "实时通讯", "信息流推荐"],
    "教育": ["在线教育", "音视频技术", "个性化推荐"],
    "医疗": ["医疗科技", "数据合规", "AI诊断"],
    "游戏": ["游戏开发", "实时渲染", "多人并发"],
    "云计算": ["分布式系统", "容器化", "laaS/PaaS"],
    "出行": ["LBS服务", "实时调度", "地图引擎"],
    "企业服务": ["SaaS", "低代码平台", "B端产品"],
}

# 职业方向 → 技能/领域标签映射（主分类15个，每个标签 ≤8汉字）
CAREER_DIRECTION_TAGS = {
    # ─── 01 后端开发 ───
    "后端开发": ["后端开发", "Java", "Go", "Python", "Spring", "微服务", "MySQL", "Redis"],
    "后端": ["后端开发", "Java", "Go", "Spring", "微服务", "分布式"],

    # ─── 02 前端开发 ───
    "前端开发": ["前端开发", "React", "Vue", "JavaScript", "TypeScript", "HTML", "CSS", "工程化"],
    "前端": ["前端开发", "React", "Vue", "JS", "TS", "工程化"],

    # ─── 03 移动开发 ───
    "移动开发": ["移动开发", "Android", "iOS", "Flutter", "RN", "Kotlin", "Swift"],
    "Android": ["Android", "Kotlin", "Java", "移动开发"],
    "iOS": ["iOS", "Swift", "移动开发"],

    # ─── 04 测试开发 ───
    "测试开发": ["测试开发", "自动化", "Selenium", "pytest", "CI/CD", "性能测试"],
    "测试": ["测试", "自动化", "功能测试", "性能测试", "接口测试"],

    # ─── 05 运维/SRE ───
    "运维": ["运维", "Docker", "K8s", "CI/CD", "监控", "Linux", "云计算"],
    "SRE": ["SRE", "运维", "K8s", "可观测性", "稳定性"],

    # ─── 06 数据分析 ───
    "数据分析": ["数据分析", "SQL", "Python", "Tableau", "可视化", "A/B测试"],

    # ─── 07 数据开发 ───
    "数据开发": ["数据开发", "Spark", "Flink", "Hadoop", "Hive", "数据仓库", "ETL"],
    "大数据": ["大数据", "Hadoop", "Spark", "Flink", "Hive", "数据仓库"],

    # ─── 08 AI/算法 ───
    "AI算法": ["AI算法", "机器学习", "深度学习", "大模型", "NLP", "CV", "Python"],
    "AI": ["AI", "机器学习", "深度学习", "大模型", "NLP", "Python"],
    "算法": ["算法", "机器学习", "深度学习", "推荐系统", "CV", "NLP"],

    # ─── 09 产品经理 ───
    "产品经理": ["产品经理", "需求分析", "PRD", "用户调研", "原型设计", "竞品分析"],
    "产品": ["产品经理", "需求分析", "产品设计", "用户研究"],

    # ─── 10 项目管理 ───
    "项目管理": ["项目管理", "Scrum", "敏捷", "JIRA", "项目计划", "风险管理"],
    "PMO": ["PMO", "项目管理", "项目集", "项目治理"],

    # ─── 11 设计 ───
    "设计": ["设计", "UI", "UX", "Figma", "设计系统", "交互设计", "用户研究"],
    "UI设计": ["UI设计", "Figma", "设计系统", "视觉设计"],
    "UX设计": ["UX设计", "交互设计", "用户研究", "可用性"],

    # ─── 12 安全 ───
    "安全": ["安全", "网络安全", "渗透测试", "数据安全", "Web安全"],

    # ─── 13 嵌入式/IoT ───
    "嵌入式": ["嵌入式", "C++", "RTOS", "Linux驱动", "物联网", "单片机"],
    "物联网": ["物联网", "IoT", "嵌入式", "边缘计算"],

    # ─── 14 架构师 ───
    "架构师": ["架构师", "系统设计", "分布式", "微服务", "高并发", "技术选型"],

    # ─── 15 技术管理 ───
    "技术管理": ["技术管理", "团队管理", "技术规划", "代码审查", "OKR", "人才培养"],
    "技术经理": ["技术经理", "团队管理", "技术管理", "人才培养"],
}


class CompanyTechExtractorNode(BaseNode):
    """从公司信息中提取职业方向标签。"""

    @property
    def name(self) -> str:
        return "公司职业方向提取"

    @property
    def input_keys(self) -> list:
        return ["company_info"]

    @property
    def output_keys(self) -> list:
        return ["company_tags"]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # 如果已有 company_tags，跳过
        if payload.get("company_tags"):
            return {}

        info = payload.get("company_info", {})
        if not info:
            raise ValueError("payload 中缺少 company_info")

        tags: List[str] = []
        text_for_match = self._build_search_text(info)

        # 1. 从行业匹配
        for industry, industry_tags in INDUSTRY_TAGS.items():
            if industry in text_for_match:
                tags.extend(industry_tags)

        # 2. 从职业方向匹配
        for direction, direction_tags in CAREER_DIRECTION_TAGS.items():
            if direction in text_for_match:
                tags.extend(direction_tags)

        # 3. 从 products 提取
        for product in info.get("products", []):
            if not product:
                continue
            product = product.strip()
            if any(kw in product for kw in ["抖音", "头条", "tiktok"]):
                tags.append("短视频平台")
            elif any(kw in product for kw in ["淘宝", "天猫", "京东", "拼多多"]):
                tags.append("电商平台")
            elif any(kw in product for kw in ["微信", "QQ", "支付宝"]):
                tags.append("超级App")
            elif any(kw in product for kw in ["飞书", "钉钉", "企业微信"]):
                tags.append("企业协作")
            elif any(kw in product for kw in ["美团", "饿了么"]):
                tags.append("本地生活")

        # 4. 添加 career_direction 本身作为标签
        career_dir = info.get("career_direction", "")
        if career_dir and career_dir not in tags:
            tags.append(career_dir)

        # 去重、去空
        seen = set()
        unique_tags = []
        for t in tags:
            t = t.strip()
            if t and t not in seen:
                seen.add(t)
                unique_tags.append(t)

        return {"company_tags": unique_tags}

    def _build_search_text(self, info: Dict[str, Any]) -> str:
        """将 company_info 拼接成用于关键词匹配的文本。"""
        parts = [
            info.get("industry", ""),
            info.get("business", ""),
            info.get("career_direction", ""),
            " ".join(info.get("products", [])),
        ]
        return " ".join(parts)
