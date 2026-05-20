"""Node 3: 解析岗位 JD。

输入:  raw_jd = "岗位职责：..."
输出:  jd_analysis = {
         "job_title": "",
         "responsibilities": [...],
         "requirements": [...],
         "preferred": [...],
         "experience_level": "",
         "education": ""
       }
"""

import re
from typing import Any, Dict, List

from ..core.node import BaseNode

# 中文 JD 段落关键词
SECTION_MARKERS = {
    "responsibilities": ["岗位职责", "工作内容", "职责描述", "工作职责", "岗位描述", "你需要做"],
    "requirements": ["任职要求", "岗位要求", "职位要求", "任职资格", "我们需要你", "希望你具备"],
    "preferred": ["加分项", "优先", "优先考虑", "有以下经验者优先", "具备以下条件优先"],
}

EDUCATION_KEYWORDS = ["本科", "硕士", "博士", "大专", "研究生", "MBA"]
EXPERIENCE_PATTERN = re.compile(r"(\d+)\s*[-~至到]\s*(\d+)\s*年")
EXPERIENCE_SINGLE = re.compile(r"(\d+)\s*年以上")


class JDAnalyzerNode(BaseNode):
    """解析 JD 文本，提取结构化信息。"""

    @property
    def name(self) -> str:
        return "JD 解析"

    @property
    def input_keys(self) -> list:
        return ["raw_jd"]

    @property
    def output_keys(self) -> list:
        return ["jd_analysis"]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if payload.get("jd_analysis"):
            return {}

        raw_jd = payload.get("raw_jd", "")
        if not raw_jd:
            print("  未提供 JD 文本，请粘贴岗位描述：")
            lines = []
            print("  (输入空行结束)")
            while True:
                try:
                    line = input()
                except EOFError:
                    break
                if not line.strip():
                    break
                lines.append(line)
            raw_jd = "\n".join(lines)

        if not raw_jd.strip():
            raise ValueError("JD 文本为空")

        sections = self._split_sections(raw_jd)
        experience = self._extract_experience(raw_jd)
        education = self._extract_education(raw_jd)
        job_title = self._guess_title(raw_jd)

        analysis = {
            "job_title": job_title,
            "responsibilities": self._format_list(sections.get("responsibilities", [])),
            "requirements": self._format_list(sections.get("requirements", [])),
            "preferred": self._format_list(sections.get("preferred", [])),
            "experience_level": experience,
            "education": education,
        }

        return {"jd_analysis": analysis}

    def _split_sections(self, text: str) -> Dict[str, str]:
        """按关键词将 JD 文本分段。"""
        lines = text.strip().split("\n")
        section_texts: Dict[str, List[str]] = {
            "responsibilities": [],
            "requirements": [],
            "preferred": [],
        }
        current_section = None

        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            matched_section = False
            for section, markers in SECTION_MARKERS.items():
                for m in markers:
                    if m in stripped and len(stripped) < 30:
                        current_section = section
                        stripped = stripped.replace(m, "").strip()
                        matched_section = True
                        break
                if matched_section:
                    break

            if current_section and stripped:
                section_texts[current_section].append(stripped)

        return section_texts

    def _format_list(self, items: List[str]) -> List[str]:
        """清洗和格式化列表项，去除序号前缀。"""
        cleaned = []
        for item in items:
            item = item.strip().lstrip("·-*•●◆").strip()
            item = re.sub(r"^\d+[.、)）]\s*", "", item).strip()
            if item and len(item) > 2:
                cleaned.append(item)
        return cleaned

    def _extract_experience(self, text: str) -> str:
        """提取经验年限要求。"""
        m = EXPERIENCE_PATTERN.search(text)
        if m:
            return f"{m.group(1)}-{m.group(2)}年"
        m = EXPERIENCE_SINGLE.search(text)
        if m:
            return f"{m.group(1)}年以上"
        return ""

    def _extract_education(self, text: str) -> str:
        """提取学历要求。"""
        found = []
        for kw in EDUCATION_KEYWORDS:
            if kw in text:
                found.append(kw)
        if "本科" in text and ("硕士" in text or "博士" in text):
            return "本科及以上"
        if "硕士" in text:
            return "硕士及以上"
        if "本科" in text:
            return "本科及以上"
        if "大专" in text:
            return "大专及以上"
        return ""

    def _guess_title(self, text: str) -> str:
        """从 JD 中猜测岗位名称。"""
        first_line = text.strip().split("\n")[0].strip()
        # 常见标题前缀
        for prefix in ["招聘", "职位：", "职位:", "岗位：", "岗位:"]:
            if prefix in first_line:
                return first_line.split(prefix)[-1].strip()
        # 取第一行作为标题（如果不太长）
        if len(first_line) < 30:
            return first_line
        return ""
