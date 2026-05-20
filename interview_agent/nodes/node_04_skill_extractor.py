"""Node 4: 提取技能要求。

输入:  company_tags, jd_analysis
输出:  skills = ["Java", "Go", "MySQL", "Redis", ...]
"""

import re
from typing import Any, Dict, List

from ..core.node import BaseNode

SKILL_KEYWORDS: Dict[str, List[str]] = {
    "编程语言": [
        "Java", "Go", "Golang", "Python", "JavaScript", "TypeScript",
        "C++", "C#", "Rust", "Scala", "Kotlin", "PHP", "Ruby", "Swift",
    ],
    "后端框架": [
        "Spring", "Spring Boot", "Spring Cloud", "MyBatis", "Django",
        "Flask", "FastAPI", "Node.js", "Express", " Gin",
    ],
    "前端框架": [
        "React", "Vue", "Angular", "jQuery", "Next.js", "Nuxt",
    ],
    "数据库": [
        "MySQL", "PostgreSQL", "MongoDB", "Redis", "Elasticsearch",
        "Oracle", "SQL Server", "SQLite", "Cassandra",
    ],
    "消息队列": [
        "Kafka", "RabbitMQ", "RocketMQ", "ActiveMQ",
    ],
    "云原生/运维": [
        "Docker", "Kubernetes", "K8s", "AWS", "Azure", "GCP",
        "Jenkins", "GitLab CI", "Terraform", "Ansible", "Nginx",
    ],
    "大数据": [
        "Hadoop", "Spark", "Flink", "Hive", "HBase", "Airflow",
    ],
    "AI/ML": [
        "TensorFlow", "PyTorch", "scikit-learn", "XGBoost", "LLM",
    ],
    "基础能力": [
        "分布式系统", "微服务", "高并发", "高可用", "系统设计",
        "设计模式", "数据结构", "算法", "网络协议", "Linux",
    ],
    "项目管理": [
        "项目管理", "PMO", "PMP", "敏捷", "Scrum", "JIRA",
        "项目集", "项目组合", "风险管理", "质量管理",
        "进度管理", "干系人管理", "敏捷管理",
    ],
    "产品/业务": [
        "需求分析", "产品设计", "产品经理", "数据分析",
        "汽车", "整车", "供应链", "智能制造",
    ],
}

# 从中文描述映射到标准技能名
SKILL_ALIASES = {
    "java": "Java",
    "golang": "Go",
    "go": "Go",
    "python": "Python",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "react": "React",
    "vue": "Vue",
    "angular": "Angular",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "spring": "Spring",
    "spring boot": "Spring Boot",
    "springboot": "Spring Boot",
    "django": "Django",
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "elasticsearch": "Elasticsearch",
    "kafka": "Kafka",
    "rabbitmq": "RabbitMQ",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "linux": "Linux",
    "微服务": "微服务",
    "分布式": "分布式系统",
    "高并发": "高并发",
    "系统设计": "系统设计",
    "设计模式": "设计模式",
    "消息队列": "消息队列",
    "项目管理": "项目管理",
    "pmo": "PMO",
    "pmp": "PMP",
    "敏捷": "敏捷开发",
    "scrum": "Scrum",
    "汽车": "汽车行业",
    "整车": "整车工程",
}


class SkillExtractorNode(BaseNode):
    """从 JD 分析和公司标签中提取技能列表。"""

    @property
    def name(self) -> str:
        return "技能提取"

    @property
    def input_keys(self) -> list:
        return ["jd_analysis", "company_tags"]

    @property
    def output_keys(self) -> list:
        return ["skills"]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if payload.get("skills"):
            return {}

        jd = payload.get("jd_analysis", {})
        company_tags = payload.get("company_tags", [])

        # 拼接所有需要扫描的文本
        search_texts = []
        search_texts.extend(jd.get("requirements", []))
        search_texts.extend(jd.get("responsibilities", []))
        search_texts.extend(jd.get("preferred", []))
        search_texts.append(jd.get("job_title", ""))
        search_texts.append(" ".join(company_tags))

        combined = " ".join(search_texts)

        # 匹配技能关键词
        found = set()
        for category, skills in SKILL_KEYWORDS.items():
            for skill in skills:
                if skill.lower() in combined.lower():
                    found.add(skill)

        # 额外匹配 SKILL_ALIASES（在原始文本中）
        combined_lower = combined.lower()
        for alias, standard_name in SKILL_ALIASES.items():
            if alias in combined_lower and standard_name not in found:
                found.add(standard_name)

        # 优先生成：按类别排序
        ordered = []
        seen = set()
        for category, skills in SKILL_KEYWORDS.items():
            for skill in skills:
                if skill in found and skill not in seen:
                    seen.add(skill)
                    ordered.append(skill)

        # 添加额外匹配的别名技能
        for s in sorted(found):
            if s not in seen:
                ordered.append(s)

        return {"skills": ordered}
