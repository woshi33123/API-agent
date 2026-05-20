"""Node 6: 生成回答建议。

输入:  questions
输出:  answers = [
         {
           "question": "...",
           "suggested_answer": "...",
           "plus_points": "...",
           "common_mistakes": "..."
         },
         ...
       ]
"""

from typing import Any, Dict, List, Optional

from ..core.node import BaseNode
from ..core.llm import call_deepseek_structured

# ──────────────────────────────────────────────
# 回答库: 与 Node 5 题库一一对应
# ──────────────────────────────────────────────

ANSWER_BANK: Dict[str, Dict[str, str]] = {
    # ─── Java ───
    "Java 中 HashMap 的工作原理": {
        "suggested_answer": "HashMap 基于数组 + 链表 + 红黑树实现。通过 key 的 hashCode() 定位数组桶，hash 冲突时用链表存储，链表长度 > 8 且数组长度 > 64 时转为红黑树。默认容量 16，负载因子 0.75，超过 threshold 扩容为 2 倍。",
        "plus_points": "能讲出红黑树转换条件、扩容时的 rehash 过程、为什么容量是 2 的幂",
        "common_mistakes": "混淆 Hashtable 和 HashMap；说不清树化的具体条件",
    },
    "JVM 内存区域划分及作用": {
        "suggested_answer": "JVM 内存分为：①堆(Heap): 对象实例分配，GC 主要区域；②虚拟机栈(Stack): 每个方法创建栈帧，存局部变量/操作数栈；③本地方法栈(Native Stack)；④方法区(Metaspace): 类信息/常量/静态变量；⑤程序计数器: 记录当前线程字节码执行位置。",
        "plus_points": "能讲 JDK 8 Metaspace 取代 PermGen 的原因；区分线程共享和私有区域",
        "common_mistakes": "把栈和堆搞混；忽略程序计数器",
    },
    "synchronized 和 ReentrantLock 的区别": {
        "suggested_answer": "synchronized 是 JVM 关键字，自动加解锁，通过 monitorenter/monitorexit 实现，JDK 6 后引入偏向锁/轻量级锁优化。ReentrantLock 是 API 级别，需手动 lock/unlock，支持可中断锁、公平锁、多个 Condition。性能上现代 JDK 两者接近。",
        "plus_points": "能讲锁升级过程（偏向锁→轻量级锁→重量级锁）；讲出 AQS 和 CLH 队列",
        "common_mistakes": "忘记 finally 中 unlock；不清楚 Lock 的 tryLock 超时机制",
    },
    "Java 内存模型 (JMM) 是什么": {
        "suggested_answer": "JMM 定义了多线程共享变量的访问规则。每个线程有工作内存(缓存变量副本)，变量修改需同步到主内存。核心三要素：可见性(volatile)、原子性(synchronized/CAS)、有序性(happens-before 原则)。",
        "plus_points": "能用 happens-before 规则推导程序执行结果；讲出 volatile 的读写屏障",
        "common_mistakes": "混淆 JMM 和 JVM 内存结构；认为 volatile 保证原子性",
    },
    "Spring Boot 核心注解及作用": {
        "suggested_answer": "@SpringBootApplication = @Configuration + @EnableAutoConfiguration + @ComponentScan。@RestController 处理 REST 请求(自动 JSON 序列化)。@Autowired/@Resource 依赖注入。@Transactional 声明式事务。@ConfigurationProperties 配置绑定。",
        "plus_points": "能讲自动配置原理(@EnableAutoConfiguration → spring.factories)；讲出条件注解(@ConditionalOnClass)",
        "common_mistakes": "混淆 @Controller 和 @RestController；不了解自动配置的加载机制",
    },

    # ─── Python ───
    "Python 列表和元组的区别": {
        "suggested_answer": "列表(list)用 []，可变，支持增删改(append/extend/pop)。元组(tuple)用 ()，不可变，创建后不能修改。元组可哈希可作为字典键，列表不行。元组更节省内存。",
        "plus_points": "能讲元组的不可变性是浅层的（元组内的可变对象仍可修改）",
        "common_mistakes": "认为元组完全不能改变；忽略空元组和单元素元组的特殊语法",
    },
    "Python GIL 对多线程的影响": {
        "suggested_answer": "GIL(全局解释器锁)确保同一时刻只有一个线程执行 Python 字节码。对 CPU 密集型任务，多线程无法利用多核，建议用 multiprocessing。对 I/O 密集型任务影响较小（I/O 操作会释放 GIL）。",
        "plus_points": "能讲 GIL 为什么存在(简化内存管理/GC)；能讲 GIL 释放时机(ticks/syscall)",
        "common_mistakes": "认为 Python 多线程完全无用；混淆 GIL 和线程安全",
    },
    "装饰器的工作原理及应用场景": {
        "suggested_answer": "装饰器是高阶函数，接收函数参数，返回包装后的函数。@decorator 等价于 func = decorator(func)。应用：日志、性能计时、权限验证、缓存、重试机制。支持带参数装饰器和多装饰器叠加。",
        "plus_points": "能实现带参数装饰器；讲出 functools.wraps 保持元信息；讲过装饰器在框架中的应用",
        "common_mistakes": "丢失原函数元信息(不用 wraps)；混淆装饰器和闭包关系",
    },
    "生成器和迭代器的区别": {
        "suggested_answer": "迭代器实现 __iter__ 和 __next__ 方法，逐个返回元素。生成器用 yield 关键字，每次执行到 yield 暂停并返回值，next() 唤醒继续执行。生成器是特殊迭代器，更简洁，适合处理大/无限序列。",
        "plus_points": "能讲 yield from 和协程的关系；讲生成器在数据处理中的应用(逐行读大文件)",
        "common_mistakes": "混淆生成器和普通函数；忽略生成器只能遍历一次",
    },
    "深拷贝和浅拷贝的区别": {
        "suggested_answer": "浅拷贝(copy.copy)创建新对象，但只复制引用，子对象仍共享。深拷贝(copy.deepcopy)递归复制所有子对象，完全独立。对于不可变对象，深浅拷贝效果相同。自定义对象可通过 __copy__/__deepcopy__ 控制。",
        "plus_points": "能讲深拷贝的循环引用处理机制；讲 copyreg 注册自定义类型的拷贝行为",
        "common_mistakes": "认为赋值(=)是拷贝；认为深拷贝一定比浅拷贝更好",
    },

    # ─── Go ───
    "goroutine 和 channel 的使用场景": {
        "suggested_answer": "goroutine 是 Go 的轻量级协程(~4KB 栈)，用 go 关键字启动。channel 是 goroutine 之间的通信管道(CSP 模型)。无缓冲 channel 同步通信，有缓冲 channel 异步。常用 select 多路复用。",
        "plus_points": "能讲 goroutine 泄漏的排查方法；讲 context 包控制 goroutine 生命周期",
        "common_mistakes": "不关闭 channel 导致泄漏；向已关闭的 channel 发送数据",
    },
    "defer 的执行顺序和用途": {
        "suggested_answer": "defer 延迟执行，在函数 return 前按 LIFO(后进先出)顺序执行。参数在 defer 声明时求值。常用：关闭文件/数据库连接、解锁 mutex、记录函数执行时间、recover panic。",
        "plus_points": "能讲 defer 的坑(循环中 defer 导致资源堆积)；讲 defer 对 return 的影响(具名返回值)",
        "common_mistakes": "认为 defer 在 return 之后执行(实际在 return 赋值之后、返回之前)；忽略 defer 性能开销",
    },
    "interface 的底层实现": {
        "suggested_answer": "Go 的 interface 底层由 (type, value) 二元组实现。eface(空接口)包含 _type 和 data 指针。iface(非空接口)包含 tab(动态类型信息/方法表)和 data 指针。接口断言用类型断言或 type switch。",
        "plus_points": "能讲 nil interface 和 nil pointer interface 的区别；讲 interface 的 2 指针开销和逃逸分析",
        "common_mistakes": "混淆 interface 为 nil 和 interface 内指针为 nil",
    },
    "slice 和 array 的区别": {
        "suggested_answer": "array 是固定长度值类型，赋值或传参时复制整个数组。slice 是引用类型(指向底层数组)，包含指针/长度/容量三个字段。slice 可动态扩容(<1024 翻倍，>1024 增加 25%)。",
        "plus_points": "能讲 slice 扩容陷阱(共享底层数组导致数据覆盖)；讲 go1.17 后的内存对齐优化",
        "common_mistakes": "认为 slice 是纯引用类型(不，它包含底层数组指针)；忽略 append 可能导致新数组分配",
    },
    "GMP 调度模型": {
        "suggested_answer": "G(goroutine)、M(machine/线程)、P(processor/逻辑处理器)。M 从 P 的本地队列取 G 执行，无 G 时从全局队列或其他 P 偷取。系统调用阻塞时 M 释放 P，P 绑定新 M。",
        "plus_points": "能讲 work stealing 和 hand off 机制",
        "common_mistakes": "混淆 GMP 和操作系统线程概念",
    },

    # ─── 数据库 ───
    "索引的底层数据结构 (B+树)": {
        "suggested_answer": "MySQL InnoDB 用 B+ 树索引。非叶子节点只存键值(索引列)，叶子节点存完整行数据。叶子节点用双向链表连接，范围查询高效。主键索引(聚簇索引)的叶子节点存整行数据，二级索引存主键值(回表查询)。",
        "plus_points": "能讲 B+ 树和 B 树的区别；讲为什么用 B+ 树不用红黑树(磁盘 I/O 次数)",
        "common_mistakes": "混淆 B+ 树和 B 树；认为非聚簇索引直接存储行地址",
    },
    "事务的 ACID 和隔离级别": {
        "suggested_answer": "ACID：原子性(Undo Log)、一致性、隔离性(Lock/MVCC)、持久性(Redo Log)。四种隔离级别：读未提交(脏读)、读已提交(不可重复读)、可重复读(MySQL 默认/幻读)、串行化(性能最低)。MVCC 实现 RC/RR。",
        "plus_points": "能讲 MVCC 的实现(ReadView/undo log 版本链)；讲 RR 级别如何解决幻读(Gap Lock)",
        "common_mistakes": "认为 RR 完全解决幻读(只能解决快照读幻读，当前读需 Gap Lock)",
    },
    "EXPLAIN 使用和查询优化": {
        "suggested_answer": "EXPLAIN 分析执行计划。关键字段：type(const/ref/range/index/ALL)、key(使用索引)、rows(扫描行数)、Extra(Using index/Using filesort/Using temporary)。优化：合理索引、避免 SELECT *、分页优化(游标分页)、覆盖索引。",
        "plus_points": "能讲 Using filesort 的优化(排序字段建索引)；讲索引下推(ICP)优化",
        "common_mistakes": "只看 key 不看 type；认为建立了索引就一定会用到",
    },
    "间隙锁和 Next-Key Lock": {
        "suggested_answer": "InnoDB RR 级别使用 Gap Lock + Next-Key Lock 防止幻读。间隙锁锁住索引记录之间的间隙，next-key lock = 行锁 + 间隙锁。唯一索引等值查询退化为行锁，非唯一索引用 next-key lock。",
        "plus_points": "能讲间隙锁导致的死锁场景；讲 RR 和 RC 在锁上的性能差异",
        "common_mistakes": "认为间隙锁只在 RR 级别存在(实际上 RC + binlog=statement 也会加间隙锁)",
    },

    # ─── Redis ───
    "Redis 支持的数据结构及场景": {
        "suggested_answer": "String(缓存/计数器/分布式锁)、Hash(对象存储)、List(消息队列/最新列表)、Set(去重/共同好友/随机抽奖)、Sorted Set(排行榜/延迟队列)、Bitmap(签到统计)、HyperLogLog(UV统计)、Geo(地理位置)。",
        "plus_points": "能讲底层编码(ziplist/skiplist/intset/raw)；讲 Redis Module 扩展(RediSearch/BloomFilter)",
        "common_mistakes": "不清楚各个结构的底层实现；用 List 做大量数据查询(O(n))",
    },
    "缓存穿透/击穿/雪崩及解决方案": {
        "suggested_answer": "穿透(查询不存在数据)：布隆过滤器或空值缓存。击穿(热点 key 过期)：互斥锁或逻辑过期(后台刷新)。雪崩(大量 key 同时过期)：过期时间加随机数、多级缓存、集群部署。",
        "plus_points": "能讲布隆过滤器原理和误判率；讲 Redis 高可用(主从/哨兵/Cluster)在雪崩中的作用",
        "common_mistakes": "混淆穿透和击穿；方案只停留在概念层面不讨论具体实现",
    },
    "RDB 和 AOF 持久化区别": {
        "suggested_answer": "RDB(快照)：全量 dump 到磁盘，文件小、恢复快，可能丢失数据(fork 后数据变化)。AOF(追加)：记录写命令，数据更完整、文件大。Redis 4.0+ 混合持久化(RDB 全量 + AOF 增量)。",
        "plus_points": "能讲 RDB save/bgsave 区别和 COW(写时复制)；讲 AOF rewrite 机制和 fsync 策略",
        "common_mistakes": "认为 RDB 不会阻塞(实际上 bgsave fork 子进程可能会卡)；开启 AOF 不考虑 fsync 策略",
    },
    "Redis 集群方案 (主从/哨兵/Cluster)": {
        "suggested_answer": "主从：一主多从，读写分离，主节点挂掉需手动切换。哨兵(Sentinel)：监控 + 自动故障转移，客户端需支持。Cluster：分片(16384 slots)，无中心架构，支持自动分片和高可用。",
        "plus_points": "能讲 Cluster 的 hash slot 和一致性哈希的区别；讲 gossip 协议通信",
        "common_mistakes": "混淆哨兵集群和数据集群；认为 Cluster 支持多 key 事务",
    },

    # ─── Kafka ───
    "Kafka 的消息模型和分区机制": {
        "suggested_answer": "Kafka 主题(Topic)分为多个分区(Partition)，分区内消息有序。生产者按 key hash 分区或轮询。消费者组内每个分区同一时刻只分配给一个消费者。分区是并行度和容灾的基本单位。",
        "plus_points": "能讲分区数对吞吐和顺序消费的影响；讲 ISR 机制保证数据不丢",
        "common_mistakes": "认为同主题所有分区有序(实际是分区内有序)；分区数越多越好(不考虑文件句柄和选举开销)",
    },
    "Kafka 如何保证消息顺序": {
        "suggested_answer": "分区内(单生产者)天然有序。跨分区需要业务方自行控制。方案：相同 key 路由到同分区(如 order_id)，或将有序消息发送到单个分区。重试可能导致乱序(设置 max.in.flight.requests.per.connection=1)。",
        "plus_points": "能讲幂等和事务对顺序的影响；讲多分区顺序消费的挑战",
        "common_mistakes": "认为 Kafka 全局有序；忽略重试可能导致的乱序",
    },
    "Kafka 的 ISR 机制和 ACK 参数": {
        "suggested_answer": "ISR(In-Sync Replicas)是与 Leader 保持同步的副本集合。ACK=0(不等待确认)、ACK=1(等待 Leader 确认)、ACK=all(等待 ISR 全部确认)。min.insync.replicas 控制最小同步副本数。",
        "plus_points": "能讲 unclean.leader.election.enable 对可用性和一致性的 trade-off",
        "common_mistakes": "认为 ACK=all 保证不丢数据(实际上 ISR 全挂且不允许选举非 ISR 副本时丢数据)",
    },
    "消息队列的应用场景有哪些": {
        "suggested_answer": "①异步处理(下单后发短信/通知)；②系统解耦(强依赖通过 MQ 转事件驱动)；③流量削峰(秒杀请求先入队列再消费)；④日志收集(集中采集和分发)；⑤数据同步(跨系统/跨机房)。",
        "plus_points": "能结合具体业务场景分析；讲出引入 MQ 带来的问题(一致性/可靠性/运维复杂度)",
        "common_mistakes": "滥用 MQ(简单同步调用也用 MQ)；不考虑消息丢失和重复消费场景",
    },
    "如何保证消息不丢失不重复": {
        "suggested_answer": "不丢失：生产者(ACK+重试)、Broker(ISR+持久化)、消费者(手动提交+业务幂等)。不重复：幂等方案(唯一ID去重/数据库主键/业务状态机)。Exactly-once 需要源头+传输+消费全链路保证。",
        "plus_points": "能讲 Kafka 的幂等生产者(enable.idempotence)和事务 API；讲 RocketMQ 的事务消息",
        "common_mistakes": "只关注 MQ 端的保证忽略业务端幂等；认为 exactly-once 是 MQ 单方可以保证的",
    },
    "Kafka/RocketMQ/RabbitMQ 选型对比": {
        "suggested_answer": "Kafka：高吞吐、持久化、适合日志/大数据/流处理，但不支持延迟消息和死信队列。RabbitMQ：功能丰富(延迟/死信/优先级)、路由灵活，但吞吐相对低。RocketMQ：Kafka 的增强版，支持事务消息/延迟消息/定时消息。",
        "plus_points": "能根据业务场景给出选型建议；讲 Kafka 的 ZooKeeper 依赖和新版 KRaft 去 ZK",
        "common_mistakes": "用 kafka 做 RabbitMQ 的场景(复杂路由/延迟消息)；不考虑生态和运维能力",
    },

    # ─── Docker ───
    "Docker 和虚拟机的区别": {
        "suggested_answer": "Docker 容器共享宿主机内核，使用 Namespace 做隔离、Cgroups 做资源限制，启动秒级，镜像 MB 级。虚拟机有独立 Guest OS，通过 Hypervisor 虚拟化硬件，启动分钟级，镜像 GB 级。",
        "plus_points": "能讲容器安全性(共享内核风险)；讲 kata container/gVisor 的轻量级虚拟化方案",
        "common_mistakes": "认为容器完全等价于轻量虚拟机(隔离性弱于虚拟机)",
    },
    "Dockerfile 最佳实践": {
        "suggested_answer": "多阶段构建(减小镜像体积)；合并 RUN 命令(减少层数)；使用 .dockerignore；非 root 用户运行；固定基础镜像 tag 不用 latest；优先使用 COPY 而非 ADD；设置 HEALTHCHECK。",
        "plus_points": "能讲 distroless 镜像和 scratch 镜像；讲 layer cache 利用技巧(chmod 放到最后)",
        "common_mistakes": "用 ADD 代替 COPY(ADD 自动解压增加不可预测性)；生产环境用 latest tag",
    },
    "容器网络模式 (bridge/host/overlay)": {
        "suggested_answer": "bridge(默认)：NAT 网络，容器有独立网络栈，端口映射访问。host：与宿主机共享网络栈，性能好但端口冲突。overlay：跨宿主机容器通信，用于 Swarm/K8s。还有 none(无网络)和 macvlan(物理网络)。",
        "plus_points": "能讲 CNI 和 Docker 网络的差异；讲 K8s 的 Pod 网络模型(每个 Pod 一个 IP)",
        "common_mistakes": "生产环境暴露端口用 bridge 映射(应该用反向代理/负载均衡)",
    },

    # ─── K8s ───
    "K8s 核心组件及作用": {
        "suggested_answer": "控制面：kube-apiserver(API 入口/RBAC/审计)、etcd(配置存储/选主)、kube-scheduler(节点调度)、kube-controller-manager(控制器)。工作节点：kubelet(Pod 生命周期管理)、kube-proxy(网络代理/负载均衡)、容器运行时(containerd/docker)。",
        "plus_points": "能讲 apiserver 的 watch 机制和 informer 模式；讲调度器如何打分(预选+优选)",
        "common_mistakes": "忽略 etcd 部署和维护的复杂性；分不清 controller-manager 和 scheduler 的职责",
    },
    "Pod 的生命周期": {
        "suggested_answer": "状态：Pending(调度中/拉取镜像) → Running(至少一个容器运行) → Succeeded(正常退出)/Failed(异常退出)。包含 Init Container(串行初始化)和多业务容器(共享网络/存储)。ReadinessProbe 就绪检查、LivenessProbe 存活检查。",
        "plus_points": "能讲 Pod 的 QoS 等级(Guaranteed/Burstable/BestEffort)；讲 PDB(PodDisruptionBudget)",
        "common_mistakes": "认为同一 Pod 容器是独立部署的(它们共享网络/IPC/Volume)",
    },
    "Service 的几种类型 (ClusterIP/NodePort/LB)": {
        "suggested_answer": "ClusterIP(默认)：集群内虚拟 IP，通过 iptables/IPVS 转发，只能集群内访问。NodePort：在每个节点开放端口，外部可通过 NodeIP:NodePort 访问。LoadBalancer：对接云厂商负载均衡器，自动创建外部 LB。Ingress：七层路由，非 Service 类型。",
        "plus_points": "能讲 kube-proxy 的三种模式(userspace/iptables/IPVS)和性能区别；讲 EndpointSlice",
        "common_mistakes": "混淆 Ingress 和 Service 类型；NodePort 端口范围不考虑防火墙",
    },

    # ─── Spring ───
    "IoC 和 DI 的原理": {
        "suggested_answer": "IoC(控制反转)将对象创建和依赖管理的控制权从代码反转到容器。DI(依赖注入)通过构造器/Setter/字段注入依赖。Spring 在启动时扫描 Bean，通过反射创建实例并注入依赖，Bean 生命周期由容器管理。",
        "plus_points": "能讲循环依赖的解决(三级缓存)；讲 BeanPostProcessor 扩展点",
        "common_mistakes": "字段注入被认为是不推荐的(应该用构造器注入)；不清楚三级缓存的细节",
    },
    "Spring AOP 的实现方式 (JDK 动态代理 vs CGLIB)": {
        "suggested_answer": "JDK 动态代理：基于接口，生成实现类的代理对象，反射调用(Java 原生)。CGLIB：基于继承，生成子类通过 ASM 字节码增强。Spring Boot 2.x+ 默认 CGLIB。AOP 应用：日志、事务、权限、性能监控。",
        "plus_points": "能讲 CGLIB 对 final 方法的限制；讲 @EnableAspectJAutoProxy 配置",
        "common_mistakes": "JDK 代理要求目标类实现接口(否则 fallback 到 CGLIB)；自调用(this.method())不触发 AOP",
    },
    "Spring 事务传播行为": {
        "suggested_answer": "PROPAGATION_REQUIRED(默认): 支持当前事务，没有则新建。REQUIRES_NEW: 挂起当前创建新事务。NESTED: 嵌套事务(JDBC savepoint)。SUPPORTS/MANDATORY/NEVER/NOT_SUPPORTED 各对应不同场景。",
        "plus_points": "能讲 REQUIRES_NEW 和 NESTED 的区别(独立提交 vs 回滚点)；讲事务失效场景(自调用/方法非 public)",
        "common_mistakes": "事务在同类方法调用中失效(代理机制)；REQUIRES_NEW 使用不当导致大量事务创建",
    },

    # ─── 微服务 ───
    "微服务拆分的原则和方法": {
        "suggested_answer": "原则：单一职责(一个服务只做一件事)、高内聚低耦合、限界上下文(DDD)。方法：按业务功能拆分(订单/商品/用户)、按拆分维度(领域/垂直/水平)。拆分策略：绞杀者模式(Strangler Fig)、修缮者模式。",
        "plus_points": "能讲 DDD 的限界上下文和聚合根在微服务中的应用；讲拆分前后的数据一致性方案",
        "common_mistakes": "拆分过于细粒度(导致分布式复杂度激增)；不考虑数据拆分方案",
    },
    "服务发现和注册中心 (Nacos/Eureka/Consul)": {
        "suggested_answer": "服务启动时向注册中心注册(IP:Port)，消费者从注册中心获取服务列表。Eureka(AP，最终一致性)用自我保护模式应对网络分区。Nacos(AP+CP 可配)支持配置中心。Consul(CP，强一致，Raft)健康检查更丰富。",
        "plus_points": "能讲 Eureka 的自我保护机制和心跳设计；讲 Nacos 的 CP/AP 模式切换",
        "common_mistakes": "认为强一致一定比最终一致好(忽略可用性 trade-off)；不处理本地缓存 failover",
    },
    "分布式事务解决方案 (Seata/TCC/Saga)": {
        "suggested_answer": "AT(Seata)：两阶段，自动补偿(解析 SQL 生成逆向 SQL)，业务无侵入。TCC：Try-Confirm-Cancel，业务需要实现三个接口，性能好但开发量大。Saga：长事务 + 补偿，适合异步流程(如旅游预订)。",
        "plus_points": "能讲 Seata AT 的全局锁和写隔离；讲 Saga 的编排(Choreography/Orchestration)模式",
        "common_mistakes": "认为分布式事务和本地事务一样强一致；TCC 空回滚和悬挂问题处理不当",
    },
    "服务熔断降级 (Sentinel/Hystrix)": {
        "suggested_answer": "熔断(Circuit Breaker)：失败率达到阈值断开，一定时间后半开尝试。降级(Degradation)：资源不足时走 fallback 逻辑(返回默认值/限流)。Sentinel 相比 Hystrix 支持更丰富的限流策略(热点/系统/来源)和控制台。",
        "plus_points": "能讲 Sentinel 的滑动窗口统计和 Leaky Bucket 算法",
        "common_mistakes": "熔断和降级混为一谈；fallback 逻辑也出异常未处理",
    },

    # ─── 分布式系统 ───
    "CAP 理论和 BASE 理论": {
        "suggested_answer": "CAP：一致性(C)、可用性(A)、分区容忍性(P)，三者不可兼得(P 必须选，在 C 和 A 间取舍)。BASE：Basically Available(基本可用)、Soft State(软状态)、Eventually Consistent(最终一致性)。BASE 是 AP 系统的实践指导。",
        "plus_points": "能讲 CP vs AP 的选型场景(金融/银行 CP，社交/媒体 AP)；讲 CAP 的误解(C 是强一致性不是最终一致性)",
        "common_mistakes": "认为 CAP 是 3 选 2(实际网络分区时必须牺牲 C 或 A)；忽略延迟(CAP 不考虑延迟只考虑停止)",
    },
    "分布式 ID 生成方案": {
        "suggested_answer": "UUID(性能好有序性差)、数据库自增(依赖单点/性能低)、Redis INCR(网络开销)、雪花算法(Snowflake：41位时间戳+10位机器+12位序列)。雪花算法变种(百度的 UidGenerator、美团的 Leaf)。",
        "plus_points": "能讲雪花算法的时钟回拨问题及解决方案(等待/备用号段)；讲 Leaf 的号段模式",
        "common_mistakes": "直接使用 UUID 做主键(性能差/索引碎片)；生产环境不考虑时钟回拨",
    },
    "分布式锁的实现方式 (Redis/ZK)": {
        "suggested_answer": "Redis SETNX + Lua：性能好、非强一致(主从切换丢锁)。RedLock：多节点加锁，但复杂且有争议。ZooKeeper：临时顺序节点 + Watch，强一致(CP)，性能低于 Redis。etcd：类似 ZK，通过 gRPC 和 Lease 实现。",
        "plus_points": "能讲 RedLock 的争议(Martin Klepmann 的批评)；讲锁的可重入性实现",
        "common_mistakes": "SETNX 不设超时导致死锁；删锁不用 Lua 脚本保证原子性(删了别人的锁)",
    },
    "共识算法 (Paxos/Raft) 简述": {
        "suggested_answer": "Paxos：Lamport 提出，难理解难实现，多个 Proposer/Acceptor/Learner。Raft：更易懂的共识算法，通过 Leader 选举 + 日志复制 + 安全机制保证一致性。核心：Term、心跳、Quorum、Commitment。",
        "plus_points": "能讲 Raft 的分裂投票(split vote)和随机超时；讲成员变更的 joint consensus",
        "common_mistakes": "认为 Raft 是 Paxos 的简化版(设计理念不同)；忽略 Quorum 大小对可用性的影响",
    },

    # ─── 高并发 ───
    "高并发系统的常用优化手段": {
        "suggested_answer": "水平扩展(加机器/分片) > 垂直扩展(加配置)。缓存(多级缓存/CDN)、异步(MQ/事件驱动)、读写分离(主从/CQRS)、分库分表(Sharding)、池化(连接池/线程池)。限流/降级/熔断保护系统。",
        "plus_points": "能讲全链路压测和容量规划；讲性能瓶颈的发现(火焰图/链路追踪)",
        "common_mistakes": "在没发现瓶颈前盲目优化；忽略缓存一致性和穿透问题",
    },
    "限流算法 (令牌桶/漏桶)": {
        "suggested_answer": "令牌桶：定时往桶里放令牌，请求消耗令牌，令牌用完则限流。允许突发流量。漏桶：请求以固定速率流出，超出则丢弃。强制平滑流量。计数器(固定窗口)：简单但有边界问题。滑动窗口：更精确。",
        "plus_points": "能讲 Sentinel 的滑动窗口实现；讲 Guava RateLimiter 的发热预热(SmoothWarmingUp)",
        "common_mistakes": "固定窗口的临界问题(流量在两个窗口边界瞬间翻倍)；忽略限流维度(全局/用户/IP)",
    },
    "读写分离和分库分表 (ShardingSphere)": {
        "suggested_answer": "读写分离：主库写、从库读(主从延迟问题)，ShardingSphere-JDBC 或 Proxy。分库分表：垂直拆分(按业务分库) + 水平拆分(按分片键分表)。分片算法(Hash/时间/Range)。全局主键(雪花算法)。",
        "plus_points": "能讲跨分片查询/分页/事务的处理方案；讲 ShardingSphere 的 SQL 解析和路由",
        "common_mistakes": "不分实际的增长率过度设计(上来就 1024 个分片)；分片键选择不当导致热点/跨分片",
    },

    # ─── 系统设计 ───
    "如何设计一个短链服务": {
        "suggested_answer": "核心：发号器生成唯一短码(62进制: a-zA-Z0-9/分布式雪花算法/预取号段)。写：长 URL → 短码 → 存 DB(MySQL + Redis 缓存)。读：访问短链 → 302 重定向 → 目标 URL。附加：过期策略、访问统计、自定义短链。",
        "plus_points": "能讲 302 vs 301 的区别(302 便于统计点击数)；讲布隆过滤器防恶意扫描",
        "common_mistakes": "用哈希做短码(哈希冲突处理复杂)；不考虑短链遍历攻击",
    },
    "如何设计一个秒杀系统": {
        "suggested_answer": "前端：限流(按钮置灰/验证码)、CDN 静态化、页面缓存。后端：请求队列(Kafka/Redis 队列削峰)、令牌桶限流。库存：Redis 预扣 + Lua 脚本原子性、MQ 异步落库。兜底：降级(非核心服务)、熔断、动态扩容。",
        "plus_points": "能讲库存预热和缓存一致性；讲 tcc 和最终一致性在库存扣减的应用",
        "common_mistakes": "认为只在数据库层面扣库存；不处理超卖和少卖",
    },
    "如何设计一个消息队列": {
        "suggested_answer": "核心模型：Producer → Broker(Topic/Partition) → Consumer Group。关键模块：消息存储(顺序写 + 分段日志)、网络通信(Netty/gRPC)、元数据管理(注册中心)、消费确认(ACK/Offset)、重试/死信、去重、扩缩容。",
        "plus_points": "能讲零拷贝(sendfile)在消息传输中的应用；讲刷盘策略(同步/异步)和性能 trade-off",
        "common_mistakes": "存储设计不考虑顺序写和随机写性能差异；消费模型不考虑 Rebalance 影响",
    },
    "如何设计一个打车系统": {
        "suggested_answer": "核心业务：乘客下单 → 司机匹配 → 路径规划 → 费用计算 → 支付/评价。关键模块：LBS(GeoHash/Redis GEO 搜索附近司机)、订单匹配(区域分桶 + 抢单/派单)、路径规划(导航引擎/Dijkstra)、价格计算。",
        "plus_points": "能讲 GeoHash 的空间填充曲线原理；讲派单的贪心匹配和 KM 算法",
        "common_mistakes": "LBS 不做区域分桶(每次全量扫描)；忽略订单超时重新分配机制",
    },

    # ─── 网络 ───
    "TCP 三次握手和四次挥手": {
        "suggested_answer": "握手：SYN → SYN-ACK → ACK。为什么三次？避免历史连接(防止旧 SYN 影响)、同步初始序列号、协商窗口/MSS。挥手：FIN → ACK → FIN → ACK。TIME_WAIT(2MSL)保证 ACK 到达、防止旧报文干扰。",
        "plus_points": "能讲 SYN Flood 攻击和 SYN Cookie；讲 TIME_WAIT 过多的问题和优化",
        "common_mistakes": "认为三次握手只建立双向连接(实际也协商了参数)",
    },
    "HTTPS 的 TLS 握手过程": {
        "suggested_answer": "ClientHello(支持的版本/密码套件) → ServerHello(选择版本/证书) → 客户端验证证书 → 密钥交换(ECDHE/RSA) → 生成会话密钥 → 加密通信开始。TLS 1.3 减少到 1-RTT(首次)和 0-RTT(恢复)。",
        "plus_points": "能讲 ECDHE 和 RSA 密钥交换的区别(前向安全性)；讲证书链验证和 CA",
        "common_mistakes": "混淆 HTTPS 和 SSL/TLS 的关系；认为 HTTPS 只能防窃听不能防篡改",
    },
    "HTTP/1.1 vs HTTP/2 vs HTTP/3": {
        "suggested_answer": "HTTP/1.1：keep-alive、管道化(队头阻塞)。HTTP/2：二进制分帧、多路复用(解决队头阻塞)、头部压缩(HPACK)、服务器推送(Segment 级队头阻塞)。HTTP/3(QUIC)：基于 UDP，0-RTT、连接迁移、彻底解决队头阻塞。",
        "plus_points": "能讲 HTTP/2 的 TCP 级队头阻塞和 HTTP/3 为什么用 UDP 解决；讲 QUIC 的连接迁移在移动端优势",
        "common_mistakes": "认为 HTTP/2 完全解决了队头阻塞(只是应用层解决了，TCP 层还在)",
    },

    # ─── Linux ───
    "常用的 Linux 性能排查命令": {
        "suggested_answer": "CPU：top/htop、vmstat、mpstat。内存：free、vmstat。磁盘：iostat、iotop、df/du。网络：netstat/ss、tcpdump、ping、mtr。整体：dstat、perf、sar。进程：ps、lsof、strace、pstack。",
        "plus_points": "能讲 /proc 文件系统各指标含义；讲 perf 采样分析热点函数",
        "common_mistakes": "只看 CPU 使用率不看 I/O wait；strace 直接在生产环境大量输出",
    },
    "进程和线程的区别": {
        "suggested_answer": "进程是资源分配的最小单位(独立地址空间/文件描述符)，线程是 CPU 调度的最小单位(共享进程资源)。进程间通信(IPC)：管道/信号/共享内存/Socket。线程同步：互斥锁/信号量/条件变量。",
        "plus_points": "能讲写时拷贝(COW)在 fork 中的应用；讲协程(用户态线程)和内核线程的区别",
        "common_mistakes": "认为多线程一定比多进程好；忽略线程安全问题的根源",
    },
    "I/O 多路复用 (select/poll/epoll)": {
        "suggested_answer": "select：监听多个 fd，有上限(1024)，O(n) 遍历。poll：无上限，仍是 O(n) 遍历。epoll(Linux)：事件驱动、O(1) 就绪通知、mmap 共享内存、支持边缘触发(ET)和水平触发(LT)。高性能网络库(Redis/Nginx/Netty)底层。",
        "plus_points": "能讲 epoll 的三种触发模式(LT/ET + oneshot)；讲 Reactor 和 Proactor 模式",
        "common_mistakes": "epoll 的边缘触发不使用非阻塞 I/O(容易阻塞)；认为 select 和 poll 比 epoll 简单",
    },

    # ─── 算法 ───
    "排序算法的时间复杂度和适用场景": {
        "suggested_answer": "快排(O(nlogn) 平均、O(n²) 最坏)：通用最快、不稳定。归并(O(nlogn))：稳定、需要额外空间。堆排序(O(nlogn))：不稳定、适合 TopK。插入排序(O(n²))：近乎有序数组时最快。工程实践(TimSort)：归并+插入混合。",
        "plus_points": "能讲快排的随机化避免最坏情况；讲 TimSort 的应用(Python/Java)",
        "common_mistakes": "默认快排是稳定的；不考虑数据特征选排序算法",
    },
    "哈希表的实现和冲突解决": {
        "suggested_answer": "哈希函数(key → index)。冲突解决：链地址法(数组+链表)、开放地址法(线性探测/二次探测/双重哈希)、再哈希法。负载因子影响性能(Java 0.75、Go 6.5)。扩容 rehash 开销大(渐进式 rehash)。",
        "plus_points": "能讲 Redis 的渐进式 rehash 和 dict 设计；讲 Go map 的 bucket 设计(8 个 slot + overflow)",
        "common_mistakes": "认为高效哈希表只需要好哈希函数(不考虑冲突和负载因子)",
    },
    "二叉树遍历方式 (前/中/后序)": {
        "suggested_answer": "前序(根左右)：DFS/序列化。中序(左根右)：BST 有序输出。后序(左右根)：删除/表达式解析。还有层序(BFS)。递归实现简单，迭代用栈模拟。Morris 遍历用线索二叉树实现 O(1) 空间。",
        "plus_points": "能讲 Morris 遍历的线索化原理；讲通过前序+中序重建二叉树",
        "common_mistakes": "混淆三种遍历的应用场景；递归解法忽略栈溢出风险",
    },

    # ─── 行为面试 ───
    "请用 STAR 原则描述你解决过的一个技术难题": {
        "suggested_answer": "S(Situation)：线上出现频繁的 Full GC 导致接口超时(某电商大促期间)。T(Task)：需要快速恢复服务并找到根因。A(Action)：dump 堆并分析找到大对象(未分页的批量查询)；优化为分页+流式处理；补充 GC 监控告警。R(Result)：Full GC 从每小时 30+ 降到 0，接口 P99 延迟降低 80%。",
        "plus_points": "有具体数据指标(量化的 before/after)；展示了问题排查的完整思路",
        "common_mistakes": "只说项目做了什么不说个人贡献；缺乏数据支撑",
    },
    "你如何与产品/设计等非技术角色协作？": {
        "suggested_answer": "①参与需求评审用技术视角提出建议(可行性和成本)；②将技术方案翻译为业务语言说明价值；③遇到分歧时用数据/原型验证代替争论；④定期同步信息保持对齐。",
        "plus_points": "举例说明成功的协作案例；讲出对业务的理解和换位思考",
        "common_mistakes": "抱怨对方不懂技术；只用技术术语沟通",
    },
    "最近学习了什么新技术？如何学的？": {
        "suggested_answer": "以学习 Rust 为例：动机(看好系统编程方向) → 官方文档(The Book) → 小项目实践(命令行工具) → 阅读开源项目源码(ripgrep) → 公司项目落地(性能敏感模块)。",
        "plus_points": "展示了自学方法和学习产出；体现了持续学习的习惯",
        "common_mistakes": "学习目标不明确(为了学而学)；没有落地和产出",
    },
    "如果让你设计一个新系统，你会怎么做？": {
        "suggested_answer": "①需求分析：功能需求 + 非功能需求(QPS/延迟/可用性/数据量)。②技术选型：根据团队技术和业务匹配度选技术栈。③概要设计：模块划分、通信方式(同步/异步)、数据存储。④详细设计：API 定义、数据模型、核心流程。⑤评审 → 实施 → 迭代。",
        "plus_points": "强调 Trade-off(没有银弹)；展示演进式架构思维(不追求一步到位)",
        "common_mistakes": "跳过需求分析直接设计；不考虑非功能需求",
    },
    "你最大的技术失败是什么？学到了什么？": {
        "suggested_answer": "例子：未做压测就上线，导致数据库连接池被打满。学到的：①任何上线必须有压测数据；②连接池大小需要根据 QPS 和 RT 计算；③熔断降级是必选项。这次之后建立了团队的上线检查清单。",
        "plus_points": "展示在失败中成长的能力；有具体的改进措施",
        "common_mistakes": "把失败包装成成功；推卸责任(怪他人/环境)",
    },
    "如何处理线上紧急故障？": {
        "suggested_answer": "①先恢复再排查(回滚/降级/重启)；②组织定位(日志/监控/链路追踪)；③确定根因；④短期修复 → 长期改进；⑤复盘沉淀(故障报告/blameless culture)。",
        "plus_points": "能讲故障分级和响应 SLA；讲 Chaos Engineering 在故障预防中的应用",
        "common_mistakes": "故障时花大量时间找根因而不是先恢复",
    },
    "你为什么离开上一家公司？": {
        "suggested_answer": "职业发展原因：当前技术栈成长遇到瓶颈，希望接触更大规模系统/新领域。客观陈述上一家公司的收获，表达对新机会的期待。不抱怨前东家。",
        "plus_points": "把离职原因与职业规划关联；展现积极正向的思考",
        "common_mistakes": "抱怨前公司/前同事；暴露薪资敏感信息",
    },
    "你对未来 3-5 年的职业规划是什么？": {
        "suggested_answer": "短期(1年)：深入业务 + 夯实技术深度，成为团队核心贡献者。中期(2-3年)：在某个技术领域(如分布式系统/稳定性)建立专长，能主导技术方案。长期(3-5年)：成长为能解决复杂问题的技术专家/架构师。",
        "plus_points": "规划与目标岗位的发展路径匹配；展示技术和业务结合的思考",
        "common_mistakes": "规划太空泛(我要努力学习)；只谈职位不谈能力成长",
    },
    "请描述一次你推动跨部门协作完成目标的经历": {
        "suggested_answer": "S：某项目涉及研发、产品、市场三个部门，各自 KPI 不同，初期进度严重滞后。T：需要协调三方在 2 个月内完成产品上线。A：先一对一沟通了解各部门顾虑 → 组织共识会对齐目标 → 用 RACI 矩阵明确分工 → 建立周同步机制 → 设置共享看板透明化进度。R：按时上线，三个部门后续主动提出沿用这套协作机制。",
        "plus_points": "能讲出具体的冲突点和解决策略；展示项目管理的系统性思维",
        "common_mistakes": "只说'开了很多会'没讲具体怎么推动的",
    },
    "你如何管理一个需求频繁变更的项目？": {
        "suggested_answer": "①建立变更控制流程(需求变更必须走 CR 提交+影响分析)；②设定变更窗口(迭代内尽量不新增，统一放到下个迭代)；③与业务方约定：小变更累积到一定量再评审，紧急变更走加急通道。④核心是在灵活性和可控性之间找平衡，关键需求不能拒绝但要有管理机制。",
        "plus_points": "能举例说明某次变更管理的实际案例，展示既满足业务又保护团队的平衡能力",
        "common_mistakes": "一味拒绝变更导致业务不满；或者来者不拒导致项目失控",
    },

    # ─── 项目管理 ───
"如何制定项目进度计划并确保按时交付": {
    "suggested_answer": "采用 WBS(工作分解结构)将项目拆解为可执行的任务包，估算每个任务的工期和依赖关系，用甘特图或关键路径法(CPM)制定进度计划。预留缓冲时间(15-20%)应对风险。确保按时交付的关键：每日站会同步进展、周报跟踪偏差、风险提前预警、关键里程碑评审。",
    "plus_points": "能讲出关键路径和浮动时间的计算方法，提到使用项目管理工具(JIRA/MS Project)的实践经验",
    "common_mistakes": "计划排得太满不留缓冲；只看进度不看质量",
},
"项目风险管理的方法和工具": {
    "suggested_answer": "风险管理四步法：识别(头脑风暴/检查表) → 评估(概率×影响矩阵) → 应对(规避/减轻/转移/接受) → 监控(风险登记册定期评审)。工具包括风险矩阵、决策树、敏感性分析。在实际项目中，每个迭代开始前做一次风险评估，重大风险设专人跟踪。",
    "plus_points": "能举例说明某个真实项目中的风险应对方案，提到定量风险分析方法",
    "common_mistakes": "风险评估一次就放下不管；只识别不跟踪",
},
"如何管理跨部门协作项目": {
    "suggested_answer": "建立清晰的项目章程明确各方职责，设立跨部门决策委员会处理升级问题。用 RACI 矩阵厘清角色。定期组织跨部门同步会，建立共享的项目仪表盘。关键成功因素：获得各部门负责人的支持、建立信任关系、冲突时关注共同目标而非部门立场。",
    "plus_points": "能讲 RACI 的具体应用案例，提到如何处理部门利益冲突的实际经验",
    "common_mistakes": "责任不清导致推诿；沟通频率不够导致信息断层",
},
"敏捷开发和传统瀑布模型的选型依据": {
    "suggested_answer": "选型依据：需求明确度(瀑布适合需求固定，敏捷适合需求快速变化)、项目规模(大型复杂项目瀑布更可控，中小型项目敏捷更灵活)、团队经验(敏捷需要自组织团队)、客户参与度(敏捷要求客户高频参与)。混合模式(敏捷+里程碑)在实践中也很常见。",
    "plus_points": "能讲出敏捷四大宣言和十二原则的实际含义，结合具体项目场景分析选型",
    "common_mistakes": "认为敏捷就是没有计划；瀑布项目不允许任何变更",
},
"如何衡量项目的成功标准": {
    "suggested_answer": "铁三角(范围/时间/成本)达标是基本要求，但现代项目管理更关注：干系人满意度、业务价值实现、团队健康度、产品质量指标。PMI 定义的 Success = 项目交付物符合要求 + 实现预期商业价值。实际工作中会用 KPI 看板量化跟踪。",
    "plus_points": "能区分项目成功和项目管理成功的不同维度，提到项目后评估的方法",
    "common_mistakes": "只看上线不看效果；忽略团队成员的成长和满意度",
},

# ─── 需求分析 ───
"如何收集和整理干系人需求": {
    "suggested_answer": "收集方法：一对一访谈、工作坊(Workshop)、问卷调查、原型演示、竞品分析。整理方法：用户故事(User Story) + 验收标准、需求优先级矩阵(如 MoSCoW 法)。核心是区分“想要”和“需要”，找到真正的业务痛点。",
    "plus_points": "能讲用户故事 INVEST 原则，提到如何处理需求冲突的实际经验",
    "common_mistakes": "只收集不验证(没确认理解是否正确)；需求来源单一",
},
"需求变更管理的流程和原则": {
    "suggested_answer": "流程：提交变更请求 → 影响分析(范围/时间/成本/质量) → CCB(变更控制委员会)审批 → 更新文档 → 通知干系人。原则：变更不可避免所以要有流程而非拒绝变更；小变更累积也要走流程；变更必须涉及基线(baseline)更新。",
    "plus_points": "能举例说明某次变更管理的实际案例，提到变更的连锁反应分析",
    "common_mistakes": "口头变更不走流程；变更影响只分析表面",
},
"如何区分用户需求和产品需求": {
    "suggested_answer": "用户需求是用户的痛点和目标(如'我想快速找到之前看过的文章')，产品需求是具体的功能方案(如'增加搜索和历史记录功能')。分析师需要透过用户的表述挖掘背后的真实需求，再转化为可落地的产品方案。工具：5 Whys 分析法、用户旅程地图。",
    "plus_points": "能举例说明用户说了'我要A'但实际需要'B'的典型案例",
    "common_mistakes": "用户说什么就做什么；产品需求堆砌功能不考虑用户体验",
},

# ─── 沟通协作 ───
"如何处理团队内部冲突": {
    "suggested_answer": "托马斯-基尔曼模型五模式：竞争/协作/妥协/回避/迁就。步骤：①私下单独了解双方立场 ②聚焦问题而非个人 ③找到共同目标 ④引导双方提出解决方案 ⑤达成一致并跟进。关键在于早发现早处理，冲突升级前介入。",
    "plus_points": "能结合具体冲突案例说明采用的解决模式和效果",
    "common_mistakes": "偏袒某一方；回避冲突导致问题恶化",
},
"如何向上汇报项目进展": {
    "suggested_answer": "原则：结论先行、数据支撑、风险预警。结构：①整体状态(红/黄/绿) ②关键进展 ③风险和问题(要有建议方案) ④下期计划。不同层级关注点不同：高管看业务价值，中层看进度和资源，客户看交付物。",
    "plus_points": "能用金字塔原理结构汇报，提到某次成功汇报获得资源支持的案例",
    "common_mistakes": "报喜不报忧；细节过多没有重点",
},
"跨团队沟通的障碍和解决方案": {
    "suggested_answer": "常见障碍：目标不一致(KPI冲突)、信息不对称、术语差异、流程不清晰。解决方案：建立沟通契约(响应时效/同步频率)、统一的文档平台、定期 cross-team sync、建立跨团队 buddy 机制、用 OKR 对齐目标。",
    "plus_points": "能讲推动跨团队协作的具体案例和量化效果",
    "common_mistakes": "假设对方已经知道信息；只通过邮件沟通不面对面",
},

}

# 通用回答模板（当题库中找不到精确匹配时）
GENERIC_ANSWER = {
    "suggested_answer": "（这道题建议结合实际项目经验回答。关键是从项目背景、技术选型、实现细节、遇到的挑战和解决方案几个角度展开，用数据说明效果。）",
    "plus_points": "结合自身项目经验展开，展示深度思考和总结能力",
    "common_mistakes": "空泛回答，缺乏具体案例和数据支撑",
}


class AnswerGeneratorNode(BaseNode):
    """为面试题生成回答建议。"""

    @property
    def name(self) -> str:
        return "回答建议生成"

    @property
    def input_keys(self) -> list:
        return ["questions", "resume_analysis"]

    @property
    def output_keys(self) -> list:
        return ["answers"]

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if payload.get("answers"):
            return {}

        questions = payload.get("questions", [])
        if not questions:
            raise ValueError("payload 中缺少 questions")

        # 优先尝试 LLM 生成
        answers = self._generate_with_llm(questions, payload)
        if answers:
            return {"answers": answers}

        # 回退模板模式
        answers = self._generate_with_template(questions)
        return {"answers": answers}

    def _generate_with_llm(
        self, questions: List[Dict], payload: Dict
    ) -> Optional[List[Dict]]:
        """使用 DeepSeek 生成回答建议（分批调用，避免超长响应）。"""
        # 简历上下文
        resume = payload.get("resume_analysis", {})
        resume_blocks = []
        if resume:
            major = resume.get("major", "")
            if major:
                resume_blocks.append(f"候选人专业背景: {major}")
            school = resume.get("school", "")
            if school:
                resume_blocks.append(f"毕业院校: {school}")
            projects = resume.get("projects", [])
            if projects:
                resume_blocks.append(f"项目经历: {'; '.join(projects[:3])}")
            experience = resume.get("experience", [])
            if experience:
                resume_blocks.append(f"工作经历: {'; '.join(experience[:3])}")
        resume_context = "\n".join(resume_blocks)
        resume_section = f"\n候选人背景（请结合候选人的实际经历给出个性化回答建议）:\n{resume_context}" if resume_context else ""

        all_answers = []
        batch_size = 3

        for start in range(0, len(questions), batch_size):
            batch = questions[start:start + batch_size]
            q_text = "\n".join(
                f"{i+1}. [{q.get('category', '')}] {q.get('question', '')}"
                for i, q in enumerate(batch)
            )

            prompt = f"""你是一名资深面试辅导专家。请为以下 {len(batch)} 道面试题提供回答建议。

面试题：
{q_text}{resume_section}

每道题回复格式：
1. suggested_answer: 详细回答（结合候选人的实际经历给出可落地的回答）
2. plus_points: 加分项
3. common_mistakes: 常见错误

以 JSON 数组返回，每项包含: question, category, suggested_answer, plus_points, common_mistakes
不要用 markdown 代码块包裹，只返回纯 JSON。"""

            result = call_deepseek_structured(prompt, max_tokens=4000, temperature=0.5)
            if not result:
                return None

            for i, item in enumerate(result):
                if isinstance(item, dict) and "suggested_answer" in item:
                    if "question" not in item and i < len(batch):
                        item["question"] = batch[i].get("question", "")
                    if "category" not in item and i < len(batch):
                        item["category"] = batch[i].get("category", "")
                    all_answers.append(item)
                else:
                    return None

        return all_answers if len(all_answers) == len(questions) else None

    def _generate_with_template(self, questions: List[Dict]) -> List[Dict]:
        answers = []
        for q in questions:
            question_text = q.get("question", "")
            bank = ANSWER_BANK.get(question_text, GENERIC_ANSWER)

            answers.append({
                "question": question_text,
                "category": q.get("category", ""),
                "focus": q.get("focus", ""),
                "suggested_answer": bank["suggested_answer"],
                "plus_points": bank["plus_points"],
                "common_mistakes": bank["common_mistakes"],
            })

        return answers
