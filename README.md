# 面试准备 Agent

根据公司名称和岗位 JD（职位描述）自动生成定制化面试题与回答建议的 CLI 工具。

## 功能

- **公司信息采集** — 输入公司名称和职业方向，分析面试侧重点
- **JD 分析** — 解析岗位描述，提取职责、要求和加分项
- **技能提取** — 自动从 JD 和公司标签中提取技能关键词
- **简历解析** — 支持 .txt / .docx / .pdf 格式，提取专业、项目经历、工作经历
- **智能出题** — 结合公司背景、JD 要求和简历经历生成面试题
- **回答建议** — 为每道题提供回答思路、加分项和常见错误

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 设置 API Key（LLM 模式，不设置则降级为模板模式）
set DEEPSEEK_API_KEY=sk-your-key-here

# 交互模式
python -m interview_agent.main

# 一步模式
python -m interview_agent.main "字节跳动" -j jd.txt -r resume.pdf
```

## 使用方式

```
python -m interview_agent.main [公司名称] [-j JD文件] [-r 简历文件]
```

| 参数 | 说明 |
|------|------|
| `公司名称` | 必填，如 "字节跳动"、"阿里巴巴" |
| `-j / --jd` | JD 文本文件路径 |
| `-r / --resume` | 简历文件路径（支持 .txt .docx .pdf .doc） |

### 交互模式

不带参数运行，按提示依次输入公司名、JD 文本和简历路径：

```
python -m interview_agent.main
```

### 一步模式

直接传参，适合快速使用：

```
python -m interview_agent.main "字节跳动" -j jd.txt -r resume.docx
```

## 项目结构

```
interview_agent/
├── main.py                       # CLI 入口
├── core/
│   ├── node.py                   # 节点基类
│   ├── flow.py                   # 流程编排器
│   └── llm.py                    # LLM 调用模块（DeepSeek API）
└── nodes/
    ├── node_01_company_info.py       # 公司信息采集
    ├── node_02_company_tech.py       # 公司技术标签提取
    ├── node_03_jd_analyzer.py        # JD 分析
    ├── node_04_skill_extractor.py    # 技能提取
    ├── node_04_resume_parser.py      # 简历解析
    ├── node_05_question_generator.py # 面试题生成
    └── node_06_answer_generator.py   # 回答建议生成
```

## LLM 模式 vs 模板模式

- **LLM 模式**（推荐）：设置 `DEEPSEEK_API_KEY` 后，使用 DeepSeek API 生成个性化题目和回答，会结合简历经历和专业背景
- **模板模式**：无需 API Key，从内置题库匹配题目和回答
