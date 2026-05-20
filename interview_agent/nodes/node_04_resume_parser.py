"""Node 4b: 解析简历信息。

输入:  resume_path (可选) 或 resume_text
       支持文件格式: .txt, .pdf, .docx, .doc
输出:  resume_analysis = {
         "major": "计算机科学与技术",
         "school": "北京大学",
         "degree": "硕士",
         "projects": ["项目名: 描述"],
         "experience": ["公司 - 岗位: 描述"],
         "internships": ["公司 - 岗位: 描述"],
         "raw_text": "全文" (用于后续 LLM 参考)
       }
"""

import os
import re
from typing import Any, Dict, List, Optional

from ..core.node import BaseNode

# ──────────────────────────────────────────────
# 正则模式
# ──────────────────────────────────────────────

# 专业匹配
MAJOR_PATTERNS = [
    re.compile(r"(?:专业|主修专业|所学专业|就读专业)[：:]\s*(.+)"),
    re.compile(r"(?:专业|主修专业|所学专业|就读专业)[：:]\s*(.+)$", re.MULTILINE),
    re.compile(r"专\s*业[：:]\s*(.+)"),
    re.compile(r"Major[：:]\s*(.+)", re.IGNORECASE),
    re.compile(r"专业名称[：:]\s*(.+)"),
    re.compile(r"(本科|硕士|博士)\s*(?:专业|就读于)\s*(.+?)(?:，|；|$|\n)"),
    re.compile(r"就读于\S+?[（(]?(.+?)[)）]?"),
    re.compile(r"^[。，；]*(.+?(?:工程|科学|技术|管理|经济|文学|理学|法学|教育|医学|艺术)\S{0,10})$", re.MULTILINE),
]

# 学校匹配
SCHOOL_PATTERNS = [
    re.compile(r"^学校[：:]\s*(.+)$", re.MULTILINE),
    re.compile(r"(?:毕业院校|就读院校|院校)[：:]\s*(.+)"),
    re.compile(r"(?:毕业[于于])\s*(.+(?:大学|学院|学校))"),
    re.compile(r"(.+(?:大学|学院))\s*[。，]"),
    re.compile(r"School[：:]\s*(.+)", re.IGNORECASE),
    re.compile(r"University[：:]\s*(.+)", re.IGNORECASE),
]

# 学历匹配
DEGREE_PATTERNS = [
    re.compile(r"(?:学历|学位|最高学历)[：:]\s*(.+)"),
    re.compile(r"(本科|硕士|博士|研究生|学士|研究生在读)"),
    re.compile(r"Degree[：:]\s*(.+)", re.IGNORECASE),
]

# 节标题（用于分段）
SECTION_HEADERS = [
    "项目经历", "项目经验", "项目",
    "工作经历", "工作经验", "工作",
    "实习经历", "实习经验", "实习",
    "教育背景", "教育经历", "教育",
    "专业技能", "技能",
    "个人总结", "自我评价",
    "project", "experience", "education", "skill",
]

# 项目/工作/实习条目识别
ENTRY_SPLIT = re.compile(r"\n(?=\d+[.、．]|\s*[•·\-–—]|\s*(?:项目|工作|实习|公司)\s*(?:[一二三四五六七八九十]|[\d]+))")


class ResumeParserNode(BaseNode):
    """解析简历文本，提取关键信息。"""

    @property
    def name(self) -> str:
        return "简历解析"

    @property
    def input_keys(self) -> list:
        return []  # 不依赖上游数据

    @property
    def output_keys(self) -> list:
        return ["resume_analysis"]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if payload.get("resume_analysis"):
            return {}

        resume_text = payload.get("resume_text", "")
        resume_path = payload.get("resume_path", "")

        # 从文件读取
        if not resume_text and resume_path:
            resume_text = self._read_file(resume_path)

        if not resume_text:
            return self._empty_result()

        analysis = self._parse(resume_text)
        return {"resume_analysis": analysis}

    def _read_file(self, path: str) -> str:
        """根据文件扩展名读取并提取文本。"""
        if not os.path.exists(path):
            print(f"  简历文件不存在: {path}")
            return ""

        ext = os.path.splitext(path)[1].lower()

        try:
            if ext == ".txt":
                text = self._read_txt(path)
            elif ext == ".pdf":
                text = self._read_pdf(path)
            elif ext == ".docx":
                text = self._read_docx(path)
            elif ext == ".doc":
                text = self._read_doc(path)
            else:
                print(f"  不支持的简历格式: {ext}，尝试作为纯文本读取")
                text = self._read_txt(path)

            if text and text.strip():
                print(f"  已读取简历: {path}")
                return text.strip()
            else:
                print(f"  未能从文件中提取到文本: {path}")
                return ""

        except Exception as e:
            print(f"  读取简历文件失败: {e}")
            return ""

    def _read_txt(self, path: str) -> str:
        """读取纯文本文件。"""
        for enc in ["utf-8", "gbk", "utf-8-sig"]:
            try:
                with open(path, "r", encoding=enc) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        # 兜底: 忽略错误
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    def _read_pdf(self, path: str) -> str:
        """使用 pypdf 读取 PDF 文件。"""
        try:
            from pypdf import PdfReader
        except ImportError:
            print("  [警告] 未安装 pypdf，无法解析 PDF")
            return ""

        try:
            reader = PdfReader(path)
            pages = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    pages.append(text)
            return "\n".join(pages)
        except Exception as e:
            print(f"  [警告] PDF 解析失败: {e}")
            return ""

    def _read_docx(self, path: str) -> str:
        """读取 .docx 文件（纯 Python，无需外部依赖）。"""
        import zipfile
        import xml.etree.ElementTree as ET

        try:
            with zipfile.ZipFile(path) as z:
                xml_content = z.read("word/document.xml")
        except zipfile.BadZipFile:
            return ""
        except KeyError:
            return ""

        # .docx 内部 XML 命名空间
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        root = ET.fromstring(xml_content)

        paragraphs = []
        for para in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
            texts = []
            for t in para.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"):
                if t.text:
                    texts.append(t.text)
            if texts:
                paragraphs.append("".join(texts))

        return "\n".join(paragraphs)

    def _read_doc(self, path: str) -> str:
        """读取旧版 .doc 文件。"""
        # 先尝试 python-docx（可能是误后缀的 .docx）
        text = self._read_docx(path)
        if text.strip():
            return text

        # 尝试 win32com（需要安装 Word）
        try:
            import win32com.client
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            doc = word.Documents.Open(os.path.abspath(path))
            text = doc.Content.Text
            doc.Close()
            word.Quit()
            return text
        except ImportError:
            print("  [提示] 未安装 pywin32，尝试使用 alternative 方式读取 .doc")
        except Exception as e:
            print(f"  [提示] Word 读取失败: {e}")

        # 兜底: 尝试用 txt 方式读取（至少能读到一些二进制文本）
        return self._read_txt(path)

    def _parse(self, text: str) -> Dict[str, Any]:
        """解析简历文本。"""
        major = self._extract_major(text)
        school = self._extract_school(text)
        degree = self._extract_degree(text)
        sections = self._split_sections(text)
        projects = self._get_section(sections, ["项目经历", "项目经验", "项目"])
        experience = self._get_section(sections, ["工作经历", "工作经验", "工作"])
        internships = self._get_section(sections, ["实习经历", "实习经验", "实习"])

        return {
            "major": major,
            "school": school,
            "degree": degree,
            "projects": self._extract_entries(projects),
            "experience": self._extract_entries(experience),
            "internships": self._extract_entries(internships),
            "raw_text": text[:3000],  # 保留前 3000 字符供 LLM 参考
        }

    def _get_section(self, sections: Dict[str, str], candidates: List[str]) -> str:
        """从 sections 中按候选 key 列表查找节内容。"""
        for key in candidates:
            if key in sections:
                return sections[key]
        # 模糊匹配: 找一个包含任一候选 key 的
        for section_key in sections:
            for candidate in candidates:
                if candidate in section_key or section_key in candidate:
                    return sections[section_key]
        return ""

    def _extract_major(self, text: str) -> str:
        """提取专业信息。"""
        for pat in MAJOR_PATTERNS:
            m = pat.search(text)
            if m:
                result = m.group(1).strip()
                # 清理噪音
                result = re.sub(r"[（(].*?[)）]", "", result).strip()
                result = re.sub(r"\s+", "", result)
                if result and len(result) <= 30:
                    return result
        return ""

    def _extract_school(self, text: str) -> str:
        """提取学校信息。"""
        for pat in SCHOOL_PATTERNS:
            m = pat.search(text)
            if m:
                result = m.group(1).strip()
                result = re.sub(r"\s+", "", result)
                if result and len(result) <= 30:
                    return result
        return ""

    def _extract_degree(self, text: str) -> str:
        """提取学历信息。"""
        for pat in DEGREE_PATTERNS:
            m = pat.search(text)
            if m:
                result = m.group(1).strip() if pat.groups >= 1 else m.group(0).strip()
                result = re.sub(r"\s+", "", result)
                if result and len(result) <= 10:
                    return result
        return ""

    def _split_sections(self, text: str) -> Dict[str, str]:
        """按节标题拆分简历文本。"""
        sections = {}
        lines = text.split("\n")
        current_section = "其他"
        current_lines = []

        for line in lines:
            stripped = line.strip()
            # 检查是否为节标题
            is_header = False
            for header in SECTION_HEADERS:
                if stripped.lower().startswith(header.lower()) and len(stripped) <= 24:
                    if current_lines:
                        sections[current_section] = "\n".join(current_lines).strip()
                    # 去掉尾部冒号、空白作为 key
                    clean_name = stripped.rstrip("：: \t")
                    current_section = clean_name
                    current_lines = []
                    is_header = True
                    break
            if not is_header:
                current_lines.append(line)

        if current_lines:
            sections[current_section] = "\n".join(current_lines).strip()

        return sections

    def _extract_entries(self, section_text: str) -> List[str]:
        """从节文本中提取条目列表。"""
        if not section_text:
            return []

        entries = []
        for line in section_text.split("\n"):
            line = line.strip()
            if not line:
                continue
            # 过滤纯标点和空行
            if re.match(r"^[\s\-•·,.;:，。；：、|/\\]*$", line):
                continue
            # 过滤单独的数字序号行
            if re.match(r"^\d+[.、．]?\s*$", line):
                continue
            # 过长或过短的忽略
            if len(line) < 4 or len(line) > 500:
                continue
            entries.append(line)

        return entries[:10]  # 最多 10 条

    def _empty_result(self) -> Dict[str, Any]:
        return {
            "resume_analysis": {
                "major": "",
                "school": "",
                "degree": "",
                "projects": [],
                "experience": [],
                "internships": [],
                "raw_text": "",
            }
        }
