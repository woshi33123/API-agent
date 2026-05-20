"""Node 5: 生成面试题。

输入:  skills, company_tags, jd_analysis
输出:  questions = [
         {"category": "技术基础", "question": "...", "focus": "..."},
         ...
       ]
"""

import json
import random
from typing import Any, Dict, List, Optional

from ..core.node import BaseNode
from ..core.llm import call_deepseek_structured

# ──────────────────────────────────────────────
# 面试题库
# ──────────────────────────────────────────────

SKILL_QUESTIONS: Dict[str, List[tuple]] = {
    "Java": [
        ("Java 中 HashMap 的工作原理", "哈希表 + 链表/红黑树"),
        ("JVM 内存区域划分及作用", "堆/栈/方法区/程序计数器"),
        ("synchronized 和 ReentrantLock 的区别", "锁机制对比"),
        ("Java 内存模型 (JMM) 是什么", "可见性/原子性/有序性"),
        ("Spring Boot 核心注解及作用", "框架基础"),
    ],
    "Python": [
        ("Python 列表和元组的区别", "可变 vs 不可变"),
        ("Python GIL 对多线程的影响", "全局解释器锁"),
        ("装饰器的工作原理及应用场景", "高阶函数"),
        ("生成器和迭代器的区别", "惰性求值"),
        ("深拷贝和浅拷贝的区别", "对象拷贝机制"),
    ],
    "Go": [
        ("goroutine 和 channel 的使用场景", "CSP 并发模型"),
        ("defer 的执行顺序和用途", "延迟调用/LIFO"),
        ("interface 的底层实现", "鸭子类型"),
        ("slice 和 array 的区别", "引用 vs 值类型"),
        ("GMP 调度模型", "协程调度"),
    ],
    "JavaScript": [
        ("闭包是什么？实际应用场景", "作用域链"),
        ("事件循环 (Event Loop) 机制", "异步/宏任务/微任务"),
        ("Promise 和 async/await 的关系", "异步编程演进"),
        ("原型链继承的实现方式", "面向对象机制"),
    ],
    "TypeScript": [
        ("TypeScript 中 type 和 interface 的区别", "类型系统"),
        ("泛型的使用场景和约束", "类型安全"),
        ("工具类型 (Partial/Pick/Omit) 的实现", "类型编程"),
    ],
    "React": [
        ("虚拟 DOM 的工作原理", "Diff 算法"),
        ("React Hooks 使用规则", "Hooks 机制"),
        ("useEffect 和 useLayoutEffect 的区别", "执行时机"),
        ("状态管理方案对比 (Redux/Zustand/Context)", "状态管理"),
    ],
    "Vue": [
        ("Vue 响应式原理 (Vue2 vs Vue3)", "数据劫持/Proxy"),
        ("computed 和 watch 的区别", "计算属性 vs 侦听器"),
        ("虚拟 DOM 和 Diff 算法", "渲染优化"),
    ],
    "MySQL": [
        ("索引的底层数据结构 (B+树)", "索引原理"),
        ("事务的 ACID 和隔离级别", "事务"),
        ("EXPLAIN 使用和查询优化", "慢查询优化"),
        ("间隙锁和 Next-Key Lock", "MVCC/锁机制"),
    ],
    "Redis": [
        ("Redis 支持的数据结构及场景", "数据结构"),
        ("缓存穿透/击穿/雪崩及解决方案", "缓存问题"),
        ("RDB 和 AOF 持久化区别", "数据持久化"),
        ("Redis 集群方案 (主从/哨兵/Cluster)", "高可用"),
    ],
    "Kafka": [
        ("Kafka 的消息模型和分区机制", "消息队列"),
        ("Kafka 如何保证消息顺序", "顺序消费"),
        ("Kafka 的 ISR 机制和 ACK 参数", "可靠性"),
    ],
    "消息队列": [
        ("消息队列的应用场景有哪些", "异步/解耦/削峰"),
        ("如何保证消息不丢失不重复", "消息可靠性"),
        ("Kafka/RocketMQ/RabbitMQ 选型对比", "中间件选型"),
    ],
    "Docker": [
        ("Docker 和虚拟机的区别", "容器 vs 虚拟机"),
        ("Dockerfile 最佳实践", "镜像构建"),
        ("容器网络模式 (bridge/host/overlay)", "网络"),
    ],
    "Kubernetes": [
        ("K8s 核心组件及作用", "架构"),
        ("Pod 的生命周期", "容器编排"),
        ("Service 的几种类型 (ClusterIP/NodePort/LB)", "服务发现"),
    ],
    "Spring": [
        ("IoC 和 DI 的原理", "控制反转"),
        ("Spring AOP 的实现方式 (JDK 动态代理 vs CGLIB)", "面向切面"),
        ("Spring 事务传播行为", "事务管理"),
    ],
    "微服务": [
        ("微服务拆分的原则和方法", "服务拆分"),
        ("服务发现和注册中心 (Nacos/Eureka/Consul)", "注册发现"),
        ("分布式事务解决方案 (Seata/TCC/Saga)", "分布式事务"),
        ("服务熔断降级 (Sentinel/Hystrix)", "稳定性保障"),
    ],
    "分布式系统": [
        ("CAP 理论和 BASE 理论", "分布式理论"),
        ("分布式 ID 生成方案", "ID 生成"),
        ("分布式锁的实现方式 (Redis/ZK)", "分布式锁"),
        ("共识算法 (Paxos/Raft) 简述", "一致性"),
    ],
    "高并发": [
        ("高并发系统的常用优化手段", "性能优化"),
        ("限流算法 (令牌桶/漏桶)", "流量控制"),
        ("读写分离和分库分表 (ShardingSphere)", "数据库扩展"),
    ],
    "系统设计": [
        ("如何设计一个短链服务", "系统设计"),
        ("如何设计一个秒杀系统", "高并发设计"),
        ("如何设计一个消息队列", "中间件设计"),
        ("如何设计一个打车系统", "LBS 服务设计"),
    ],
    "网络协议": [
        ("TCP 三次握手和四次挥手", "传输层"),
        ("HTTPS 的 TLS 握手过程", "网络安全"),
        ("HTTP/1.1 vs HTTP/2 vs HTTP/3", "协议演进"),
    ],
    "Linux": [
        ("常用的 Linux 性能排查命令", "系统排查"),
        ("进程和线程的区别", "操作系统"),
        ("I/O 多路复用 (select/poll/epoll)", "I/O 模型"),
    ],
    "数据结构与算法": [
        ("排序算法的时间复杂度和适用场景", "基础算法"),
        ("哈希表的实现和冲突解决", "数据结构"),
        ("二叉树遍历方式 (前/中/后序)", "树"),
    ],
    # ─── 移动开发 ───
    "移动开发": [
        ("Android Activity 生命周期", "Android基础"),
        ("iOS 的 ARC 内存管理机制", "iOS基础"),
        ("Flutter 的 Widget 树和渲染原理", "跨平台开发"),
        ("移动端性能优化有哪些手段", "性能优化"),
        ("React Native 和 Flutter 的选型对比", "跨平台框架选型"),
    ],
    "iOS": [
        ("iOS 的 RunLoop 机制", "iOS基础"),
        ("Swift 和 Objective-C 的区别", "语言特性"),
        ("iOS 应用沙盒机制", "安全机制"),
    ],
    "Android": [
        ("Android 四大组件及作用", "Android基础"),
        ("Android Handler 机制", "消息机制"),
        ("Android 性能优化 (布局/内存/启动)", "性能优化"),
    ],

    # ─── 测试开发 ───
    "测试开发": [
        ("自动化测试策略如何设计 (金字塔模型)", "测试策略"),
        ("接口测试和单元测试的区别和侧重", "测试方法"),
        ("性能测试的关键指标和常用工具", "性能测试"),
        ("如何保证测试用例的覆盖率", "质量保障"),
        ("CI/CD 中如何集成自动化测试", "持续集成"),
        ("Mock 和 Stub 的区别和使用场景", "测试技术"),
    ],

    # ─── 数据分析 ───
    "数据分析": [
        ("AB 测试的原理和统计显著性", "实验设计"),
        ("SQL 窗口函数的使用场景", "数据查询"),
        ("数据指标体系如何搭建", "指标体系"),
        ("用户留存分析的常用方法 (同期群/归因)", "用户分析"),
        ("数据可视化的基本原则", "数据呈现"),
    ],

    # ─── 数据开发 ───
    "数据开发": [
        ("数据仓库分层设计 (ODS/DWD/DWS/ADS)", "数仓建模"),
        ("实时流处理和批处理的区别 (Lambda/Kappa)", "实时计算"),
        ("Spark 的 RDD/DataFrame/DataSet 区别", "计算引擎"),
        ("数据质量保障方案", "数据治理"),
        ("Kafka 在数据管道中的作用", "消息集成"),
    ],

    # ─── AI/算法 ───
    "AI算法": [
        ("过拟合和欠拟合的原因及解决方法", "模型训练"),
        ("Transformer 自注意力机制的原理", "深度学习"),
        ("模型评估指标 (精确率/召回率/AUC/F1)", "模型评估"),
        ("特征工程的方法和技巧", "特征处理"),
        ("模型部署和服务化 (MLOps)", "模型服务"),
    ],
    "大模型": [
        ("大模型的幻觉问题及缓解方案", "LLM可靠性"),
        ("Prompt Engineering 的核心技巧", "提示词工程"),
        ("RAG 检索增强生成的架构设计", "RAG"),
        ("模型微调 (Fine-tuning) 的方法和选型", "模型微调"),
    ],
    "NLP": [
        ("词向量的演进 (Word2Vec/BERT/LLM)", "NLP基础"),
        ("文本分类和情感分析的方法", "文本分析"),
        ("序列标注任务 (NER/分词) 的实现", "序列标注"),
    ],
    "计算机视觉": [
        ("CNN 卷积神经网络的核心思想", "CV基础"),
        ("目标检测算法 (YOLO/Faster R-CNN) 对比", "目标检测"),
        ("图像分割 (语义/实例/全景) 的区别", "图像分割"),
    ],

    # ─── 产品经理 ───
    "产品经理": [
        ("如何发现和验证用户需求", "需求挖掘"),
        ("PRD 文档的核心要素和撰写技巧", "文档能力"),
        ("如何做产品数据分析驱动决策", "数据驱动"),
        ("MVP 最小可行产品的设计原则", "产品方法"),
        ("B端和C端产品的设计差异", "产品思维"),
        ("如何进行有效的竞品分析", "竞品分析"),
    ],

    # ─── 设计 ───
    "UI设计": [
        ("设计系统的搭建和维护", "设计系统"),
        ("Figma 组件库的管理方法", "设计工具"),
        ("移动端和 Web 端设计差异", "跨平台设计"),
    ],
    "UX设计": [
        ("用户研究的方法和流程", "用户研究"),
        ("可用性测试如何实施", "可用性"),
        ("信息架构的设计原则", "信息架构"),
    ],

    # ─── 安全 ───
    "安全": [
        ("OWASP Top 10 常见 Web 漏洞及防护", "Web安全"),
        ("SQL 注入的原理和防御", "注入攻击"),
        ("XSS 和 CSRF 的区别与防御", "前端安全"),
        ("如何设计安全的身份认证系统 (OAuth2/JWT)", "认证安全"),
        ("数据安全分级和加密方案", "数据安全"),
    ],

    # ─── 嵌入式 ───
    "嵌入式": [
        ("中断和轮询的区别及选择", "嵌入式基础"),
        ("RTOS 的任务调度机制", "实时系统"),
        ("I2C/SPI/UART 通信协议的区别", "通信协议"),
        ("内存管理 (堆/栈/静态区) 在嵌入式中的考量", "内存管理"),
    ],

    # ─── 技术管理 ───
    "技术管理": [
        ("技术团队的目标管理 (OKR/KPI) 如何落地", "目标管理"),
        ("如何进行有效的代码审查", "质量管理"),
        ("技术债务如何识别和治理", "技术债"),
        ("如何做技术规划和 roadmap", "技术规划"),
        ("技术方案评审的关键关注点", "方案评审"),
        ("如何培养和辅导初中级工程师", "团队培养"),
    ],

    # ─── 运营 ───
    "运营": [
        ("用户增长的模型 (AARRR) 及实践", "增长模型"),
        ("如何做用户分层运营", "用户运营"),
        ("活动运营的全流程设计", "活动运营"),
        ("数据驱动运营决策的方法", "数据运营"),
    ],

    # ─── 架构 ───
    "架构": [
        ("DDD 领域驱动设计的核心概念", "DDD"),
        ("如何做技术选型 (数据库/框架/中间件)", "技术选型"),
        ("系统架构演进的原则 (演进式架构)", "架构演进"),
        ("CQRS 命令查询职责分离模式", "架构模式"),
    ],

    "项目管理": [
        ("如何制定项目进度计划并确保按时交付", "项目计划"),
        ("项目风险管理的方法和工具", "风险管理"),
        ("如何管理跨部门协作项目", "跨部门协作"),
        ("敏捷开发和传统瀑布模型的选型依据", "开发流程"),
        ("如何衡量项目的成功标准", "项目评估"),
    ],
    "需求分析": [
        ("如何收集和整理干系人需求", "需求收集"),
        ("需求变更管理的流程和原则", "变更管理"),
        ("如何区分用户需求和产品需求", "需求分析"),
        ("编写需求文档的关键要素", "文档规范"),
    ],
    "沟通协作": [
        ("如何处理团队内部冲突", "冲突管理"),
        ("如何向上汇报项目进展", "汇报技巧"),
        ("跨团队沟通的障碍和解决方案", "沟通效率"),
    ],
}

# 行为面试题
BEHAVIORAL_QUESTIONS = [
    ("请用 STAR 原则描述你解决过的一个技术难题", "问题解决能力"),
    ("你如何与产品/设计等非技术角色协作？", "团队协作"),
    ("最近学习了什么新技术？如何学的？", "学习能力"),
    ("如果让你设计一个新系统，你会怎么做？", "架构思维"),
    ("你最大的技术失败是什么？学到了什么？", "反思能力"),
    ("如何处理线上紧急故障？", "应急响应"),
    ("你为什么离开上一家公司？", "职业规划"),
    ("你对未来 3-5 年的职业规划是什么？", "发展方向"),
    ("请描述一次你推动跨部门协作完成目标的经历", "跨部门推动力"),
    ("你如何管理一个需求频繁变更的项目？", "变更管理"),
]


class QuestionGeneratorNode(BaseNode):
    """根据技能列表生成面试题。"""

    @property
    def name(self) -> str:
        return "面试题生成"

    @property
    def input_keys(self) -> list:
        return ["skills", "resume_analysis"]

    @property
    def output_keys(self) -> list:
        return ["questions"]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if payload.get("questions"):
            return {}

        skills = payload.get("skills", [])
        # skills 为空时根据职业方向注入默认技能
        if not skills:
            career_dir = payload.get("company_info", {}).get("career_direction", "")
            dir_to_skills = {
                "后端开发": ["Java", "Go", "MySQL", "Redis", "微服务"],
                "前端开发": ["React", "Vue", "JavaScript", "TypeScript"],
                "移动开发": ["Android", "iOS", "Flutter", "移动开发"],
                "测试开发": ["测试开发", "自动化", "CI/CD", "性能测试"],
                "运维": ["Docker", "Kubernetes", "CI/CD", "Linux"],
                "SRE": ["Docker", "Kubernetes", "监控", "Linux"],
                "数据分析": ["数据分析", "SQL", "Python", "AB测试"],
                "数据开发": ["数据开发", "Spark", "Flink", "Hadoop", "Kafka"],
                "AI算法": ["AI算法", "机器学习", "大模型", "Python"],
                "AI": ["AI算法", "机器学习", "大模型", "Python"],
                "算法": ["算法", "机器学习", "深度学习", "推荐系统"],
                "产品经理": ["产品经理", "需求分析", "数据分析"],
                "项目管理": ["项目管理", "需求分析", "沟通协作"],
                "PMO": ["项目管理", "需求分析", "沟通协作"],
                "设计": ["UI设计", "UX设计", "交互设计"],
                "UI设计": ["UI设计", "UX设计", "Figma"],
                "UX设计": ["UX设计", "用户研究", "交互设计"],
                "安全": ["安全", "网络安全", "数据安全"],
                "嵌入式": ["嵌入式", "C++", "物联网"],
                "物联网": ["嵌入式", "C++", "物联网"],
                "架构师": ["架构师", "系统设计", "分布式", "微服务", "高并发"],
                "技术管理": ["技术管理", "项目管理", "系统设计"],
                "技术经理": ["技术管理", "项目管理", "系统设计"],
            }
            matched = [v for k, v in dir_to_skills.items() if k in career_dir]
            skills = matched[0] if matched else ["项目管理", "沟通协作", "需求分析"]

        # 优先尝试 LLM 生成
        questions = self._generate_with_llm(payload)
        if questions:
            return {"questions": questions}

        # 回退模板模式
        payload["skills"] = skills
        questions = self._generate_with_template(payload)
        return {"questions": questions}

    def _generate_with_llm(self, payload: Dict[str, Any]) -> Optional[List[Dict[str, str]]]:
        """使用 DeepSeek 生成面试题。"""
        skills = payload.get("skills", [])
        company_tags = payload.get("company_tags", [])
        jd = payload.get("jd_analysis", {})
        resume = payload.get("resume_analysis", {})

        # 简历上下文
        resume_blocks = []
        if resume:
            major = resume.get("major", "")
            if major:
                resume_blocks.append(f"候选人的专业背景: {major}")
            projects = resume.get("projects", [])
            if projects:
                resume_blocks.append(f"项目经历: {'; '.join(projects[:3])}")
            experience = resume.get("experience", [])
            if experience:
                resume_blocks.append(f"工作经历: {'; '.join(experience[:3])}")
            internships = resume.get("internships", [])
            if internships:
                resume_blocks.append(f"实习经历: {'; '.join(internships[:3])}")

        resume_context = "\n".join(resume_blocks)
        resume_section = f"\n候选人背景（请适当将面试题与候选人的实际经历和背景做关联）:\n{resume_context}" if resume_context else ""

        prompt = f"""你是一个资深的面试辅导专家。请根据以下信息生成 10 道高质量面试题。

技能要求: {skills}
公司技术标签: {company_tags}
岗位: {jd.get('job_title', '')}
职责: {json.dumps(jd.get('responsibilities', []), ensure_ascii=False)}
要求: {json.dumps(jd.get('requirements', []), ensure_ascii=False)}{resume_section}

请生成涵盖以下类别的题目：
1. 技术基础知识（针对所列技能）
2. 项目实践/架构设计（结合候选人的实际项目经历出题）
3. 行为面试（STAR 原则）

要求：
- 贴合岗位实际工作场景
- 难度从基础到深入递进
- 部分题目可以结合候选人的专业背景和项目经历

请以 JSON 数组格式返回，每道题包含：
- category: "技术基础" / "系统设计" / "行为面试"
- question: 问题内容
- focus: 考察点"""

        result = call_deepseek_structured(prompt)
        if result:
            # 验证结构
            valid = []
            for item in result:
                if isinstance(item, dict) and "question" in item:
                    valid.append({
                        "category": item.get("category", "技术基础"),
                        "question": item["question"],
                        "focus": item.get("focus", ""),
                    })
            if valid:
                return valid
        return None

    def _generate_with_template(self, payload: Dict[str, Any]) -> List[Dict[str, str]]:
        """模板模式生成面试题。"""
        skills = payload.get("skills", [])
        used_pool = set()
        questions: List[Dict[str, str]] = []

        # 1. 技术题 - 根据技能从题库匹配
        tech_count = max(3, min(len(skills) * 2, 7))
        for skill in skills:
            if len(questions) >= tech_count:
                break
            for key in self._match_keys(skill):
                pool = SKILL_QUESTIONS.get(key, [])
                for q, focus in pool:
                    if q not in used_pool and len(questions) < tech_count:
                        used_pool.add(q)
                        questions.append({
                            "category": "技术基础",
                            "question": q,
                            "focus": focus,
                        })

        # 2. 系统设计题 (针对高级技能)
        has_arch = any(s in skills for s in ["分布式系统", "微服务", "系统设计", "高并发"])
        if has_arch:
            design_pool = SKILL_QUESTIONS.get("系统设计", [])
            for q, focus in design_pool:
                if q not in used_pool:
                    used_pool.add(q)
                    questions.append({
                        "category": "系统设计",
                        "question": q,
                        "focus": focus,
                    })
                    break

        # 3. 行为面试题
        beh_pool = BEHAVIORAL_QUESTIONS[:]
        random.shuffle(beh_pool)
        beh_needed = max(2, 10 - len(questions))
        for q, focus in beh_pool:
            if len(questions) >= 10:
                break
            if q not in used_pool:
                used_pool.add(q)
                questions.append({
                    "category": "行为面试",
                    "question": q,
                    "focus": focus,
                })

        return questions

    def _match_keys(self, skill: str) -> List[str]:
        """将技能名匹配到题库的 key。"""
        skill_lower = skill.lower().replace(" ", "")
        # 直接匹配
        for key in SKILL_QUESTIONS:
            if key.lower().replace(" ", "") == skill_lower:
                return [key]
        # 模糊匹配
        for key in SKILL_QUESTIONS:
            if skill_lower in key.lower() or key.lower() in skill_lower:
                return [key]
        return []
