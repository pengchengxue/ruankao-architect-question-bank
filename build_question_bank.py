#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建软考系统架构设计师题库：网络真题清洗版 + 本地练习 + 自编拓展/2026新趋势题。

数据源：
- hongge-ai/ruankao-senior-architecture-designer（2016-2025 历年真题清洗交叉校对版 + 教材章节核查记录）
- 本地「软考架构师」24 篇 md 中的练习题与知识点 ID 体系
- 自编拓展题库.json（多选题 + 2026 新趋势自编题，明确标注非真题）

输出：
- 软考题库数据.json
- 软考架构师刷题题库.html（由 render_site.py 组装，本脚本先产出数据）
"""
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLEAN = Path("/tmp/rk_sources/cleaned")
VERIFY = Path("/tmp/rk_sources/verify")
LOCAL = ROOT / "软考架构师"
EXTRA = ROOT / "自编拓展题库.json"
DATA_OUT = ROOT / "软考题库数据.json"

CHAPTERS = {
    1: "绪论",
    2: "计算机系统基础知识",
    3: "信息系统基础知识",
    4: "信息安全技术基础知识",
    5: "软件工程基础知识",
    6: "数据库设计基础知识",
    7: "系统架构设计基础知识",
    8: "系统质量属性与架构评估",
    9: "软件可靠性基础知识",
    10: "软件架构的演化和维护",
    11: "未来信息综合技术",
    12: "信息系统架构设计理论与实践",
    13: "层次式架构设计理论与实践",
    14: "云原生架构设计理论与实践",
    15: "面向服务架构设计理论与实践",
    16: "嵌入式系统架构设计理论与实践",
    17: "通信系统架构设计理论与实践",
    18: "安全架构设计理论与实践",
    19: "大数据架构设计理论与实践",
    20: "系统架构设计师论文写作要点",
}

# 多维专题分类（用户可自由按专题组卷）
TOPIC_RULES = [
    ("架构风格与架构设计", r"架构风格|分层架构|事件驱动|管道.?过滤器|微内核|MVC|4\+1视图|ABSD|DSSA|架构复用|领域驱动|DDD|架构决策|ADR|黑板|解释器|反应器|CQRS|架构权衡|基于架构的软件开发"),
    ("质量属性与架构评估", r"质量属性|ATAM|效用树|权衡点|敏感点|风险点|可修改性|可用性|性能|安全性|可测试性|易用性|架构评估|质量场景|SAAM|CBAM"),
    ("数据库与数据架构", r"数据库|关系模式|范式|SQL|事务|ACID|索引|ER图|E-R|分片|分区|NoSQL|Redis|MongoDB|缓存|数据模型|数据湖|数据仓库|OLTP|OLAP|数据集成|ETL|CDC|主从复制|CAP|BASE|分布式事务"),
    ("嵌入式系统", r"嵌入式|RTOS|实时操作系统|VxWorks|μC/OS|uC/OS|FreeRTOS|ARM|DSP|FPGA|BSP|板级支持|CAN总线|ROS|微控制器|交叉编译|JTAG|看门狗|中断|嵌入式软件"),
    ("计算机系统与硬件", r"CPU|指令|流水线|Cache|高速缓存|主存|内存|虚拟存储|页式|段式|段页式|位示图|DMA|总线|I/O|中断|操作系统|进程|线程|死锁|调度|文件系统|计算机组成|体系结构|RISC|CISC"),
    ("网络与通信架构", r"OSI|TCP/IP|UDP|HTTP|DNS|SMTP|FTP|路由|交换机|以太网|5G|SDN|网络切片|移动通信|通信网络|数据通信|奈奎斯特|香农|编码|调制|防火墙|网闸|网络架构|物联网|边缘计算"),
    ("信息安全与安全架构", r"加密|解密|对称|非对称|RSA|DES|AES|数字签名|数字证书|PKI|哈希|散列|访问控制|RBAC|MAC|DAC|认证|授权|病毒|木马|攻击|漏洞|安全模型|BLP|Biba|WPDRRC|零信任|等保|安全架构|脱敏|审计|堡垒机|WAF"),
    ("设计模式与 UML", r"设计模式|Factory Method|Abstract Factory|Singleton|Prototype|Builder|Adapter|Bridge|Composite|Decorator|Facade|Flyweight|Proxy|Observer|Strategy|Template Method|Chain of Responsibility|Command|Iterator|Mediator|Memento|State|Visitor|Interpreter|开闭原则|里氏替换|依赖倒置|单一职责|接口隔离|迪米特|合成复用|SOLID|UML|类图|序列图|状态图|用例图|聚合|组合关系"),
    ("软件工程与项目管理", r"需求工程|需求分析|UML|用例|类图|序列图|软件测试|单元测试|集成测试|回归测试|白盒|黑盒|覆盖|软件开发模型|敏捷| Scrum|XP|瀑布|原型|构件|净室|项目管理|进度|甘特图|PERT|风险|配置管理|版本控制|CMMI|软件工程|设计原则|设计模式"),
    ("可靠性与架构演化", r"可靠性|可用度|MTBF|MTTR|失效率|容错|冗余|恢复块|N版本|双机|集群|备份|容灾|演化|维护|重构|技术债|可维护性|软件维护|故障树|可靠性建模"),
    ("云原生与分布式", r"云原生|Kubernetes|K8s|Docker|容器|Service Mesh|服务网格|Serverless|无服务器|DevOps|CI/CD|可观测性|微服务治理|限流|熔断|降级|注册中心|API网关|负载均衡|分布式锁|分布式系统|Sentinel|Istio"),
    ("SOA与信息系统架构", r"SOA|Web Service|WSDL|SOAP|UDDI|ESB|企业服务总线|ERP|CRM|SCM|MIS|DSS|TPS|OAS|决策支持|办公自动化|信息系统架构|企业架构|TOGAF|业务架构|数据架构|应用架构|技术架构"),
    ("大数据与未来技术", r"大数据|Lambda|Kappa|Hadoop|Spark|Flink|MapReduce|流计算|批处理|人工智能|大模型|LLM|RAG|机器学习|数字孪生|信息物理系统|CPS|机器人|云计算|量子"),
    ("标准知识产权与数学", r"著作权|专利|商标|知识产权|标准|国标|ISO|IEEE|GB/T|概率|排列组合|运筹|线性规划|图论|最短路径|关键路径|数学|英语|English"),
    ("论文写作", r"论文|写作|摘要|论题|论述"),
]

# 章节号 -> 默认专题（保证核查记录映射绝对精准）
CH_TO_TOPIC = {
    1: ["架构风格与架构设计"],
    2: ["计算机系统与硬件"],
    3: ["SOA与信息系统架构"],
    4: ["信息安全与安全架构"],
    5: ["软件工程与项目管理"],
    6: ["数据库与数据架构"],
    7: ["架构风格与架构设计"],
    8: ["质量属性与架构评估"],
    9: ["可靠性与架构演化"],
    10: ["可靠性与架构演化"],
    11: ["大数据与未来技术"],
    12: ["SOA与信息系统架构"],
    13: ["架构风格与架构设计"],
    14: ["云原生与分布式"],
    15: ["SOA与信息系统架构"],
    16: ["嵌入式系统"],
    17: ["网络与通信架构"],
    18: ["信息安全与安全架构"],
    19: ["大数据与未来技术"],
    20: ["论文写作"],
}

# 本地知识点 ID 体系（来自 01_每日卡片 / 02_知识点库）
LOCAL_KPS = {
    "CH01-01": ("系统架构的定义与发展历程", 1, r"系统架构|架构定义|组件|连接件|约束"),
    "CH01-02": ("软件架构的常用分类及建模方法", 1, r"架构风格|4\+1视图|分层|事件驱动|MVC|建模"),
    "CH01-03": ("系统工程与信息系统基础", 1, r"霍尔三维|系统工程|ERP|CRM|SCM|开发方法"),
    "CH01-04": ("信息系统类型 ERP/CRM/SCM 深化", 1, r"ERP|CRM|SCM|企业资源|供应链|客户关系"),
    "CH02-01": ("计算机系统硬件基础", 2, r"CPU|RISC|CISC|流水线|Cache|主存|总线|DMA|寻址"),
    "CH02-02": ("操作系统与并发", 2, r"进程|线程|调度|死锁|访管中断|段式|页式|虚拟存储|文件系统"),
    "CH02-03": ("计算机 networks 与数据通信", 2, r"TCP/IP|OSI|奈奎斯特|香农|编码|交换|路由器|5G|SDN"),
    "CH02-04": ("存储与性能计算", 2, r"Cache|命中率|平均访问时间|位示图|磁盘|流水线|吞吐率|加速比|Am Dahl|阿姆达尔"),
    "CH02-05": ("嵌入式系统与多媒体", 2, r"嵌入式|RTOS|多媒体|压缩|编码标准|温度等级"),
    "CH02-06": ("系统性能与可靠性基础", 2, r"性能|可靠性|MTBF|MTTR|可用度|基准测试|性能计算"),
    "CH03-01": ("信息系统基础知识", 3, r"信息系统|TPS|MIS|DSS|ES|OAS|霍尔|系统工程"),
    "CH03-02": ("典型信息系统架构模型", 3, r"ERP|CRM|SCM|电子政务|电子商务|典型信息系统"),
}


def clean_math(s: str) -> str:
    s = s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    for _ in range(3):
        s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
    for k, v in {
        r"\Delta": "Δ", r"\delta": "δ", r"\mu": "μ", r"\tau": "τ", r"\sigma": "σ",
        r"\alpha": "α", r"\beta": "β", r"\pi": "π", r"\lambda": "λ", r"\theta": "θ",
        r"\Sigma": "Σ", r"\times": "×", r"\div": "÷", r"\le": "≤", r"\ge": "≥",
        r"\neq": "≠", r"\approx": "≈", r"\infty": "∞", r"\sqrt": "√", r"\cdot": "·",
        r"\left": "", r"\right": "", r"\,": "", r"\;": "", r"\quad": " ",
    }.items():
        s = s.replace(k, v)
    s = re.sub(r"\^\{([^}]+)\}", r"^\1", s)
    s = re.sub(r"_\{([^}]+)\}", r"_\1", s)
    return s.replace("$", "")


def clean_text(s: str) -> str:
    s = clean_math(s)
    s = re.sub(r"(?m)^>\s*题[图表][^\n]*$", "", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]+\)", "[图示/表格，见原题]", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("（ ）", "（____）").replace("( )", "(____)")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def parse_verification():
    """从年度核查记录提取 (slug, 题号/试题标题) -> (章节代码, 章节名)。"""
    mapping = {}
    for f in sorted(VERIFY.glob("*核查记录.md")):
        text = f.read_text(encoding="utf-8")
        cur_slug = None
        for line in text.splitlines():
            m = re.match(r"^##\s+(\d{4}-h\d-(?:comprehensive|case-analysis|essay))", line)
            if m:
                cur_slug = m.group(1)
                continue
            if not cur_slug or not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not cells:
                continue
            first = cells[0]
            nm = re.search(r"\[(第\d+(?:[-–]\d+)?题|试题[一二三四五六七八九十][^]]*)\]", first)
            sec = None
            for c in cells[1:]:
                sm = re.search(r"\[(\d{1,2}\.\d{2})\s+([^\]]+)\]\(", c)
                if sm:
                    sec = (sm.group(1), sm.group(2).strip())
                    break
            if nm and sec:
                key = nm.group(1).replace("–", "-")
                mapping.setdefault(cur_slug, {})[key] = sec
                # 题组如 第7-9题 -> 逐题
                gm = re.match(r"第(\d+)-(\d+)题", key)
                if gm:
                    for n in range(int(gm.group(1)), int(gm.group(2)) + 1):
                        mapping[cur_slug].setdefault(f"第{n}题", sec)
    return mapping


def choose_topics(ch_no: int, text: str, sec_name: str, qtype: str):
    hits = []
    for name, pat in TOPIC_RULES:
        if qtype == "essay" and name == "论文写作":
            continue
        if re.search(pat, text, re.I):
            hits.append(name)
    # 章节默认专题优先（核查记录定位权威）
    default = CH_TO_TOPIC.get(ch_no, [])
    for t in default:
        if t not in hits:
            hits.insert(0, t)
    # 第2章内细分专题（嵌入式、网络、性能计算）
    if ch_no == 2:
        if re.search(r"嵌入式|RTOS|VxWorks|μC/OS|ARM|DSP|温度等级", text):
            hits.insert(0, "嵌入式系统")
        if re.search(r"TCP/IP|OSI|奈奎斯特|香农|5G|SDN|交换机|路由器|以太网", text):
            hits.insert(0, "网络与通信架构")
    return hits[:4] or ["架构风格与架构设计"]


def kp_ids_for(ch_no: int, text: str):
    out = []
    for kid, (name, ch, pat) in LOCAL_KPS.items():
        if ch == ch_no and re.search(pat, text, re.I):
            out.append(kid)
    return out[:3]


def parse_comprehensive(path: Path, slug: str, vmap: dict, docs: list):
    text = path.read_text(encoding="utf-8")
    # 按题目标题切块（保留单个题与题组）
    parts = re.split(r"(?m)^(#{2,3})\s+(第[\d\-–]+题)\s*$", text)
    blocks = []
    for i in range(1, len(parts), 3):
        blocks.append((parts[i + 1].replace("–", "-"), parts[i + 2]))
    seq = 0
    group_stem = ""
    group_range = (0, 0)
    for label, body in blocks:
        m_label = re.fullmatch(r"第(\d+)题", label)
        if not m_label:
            # 题组标题块：保存共用题干供后续子题使用
            shared = clean_text("\n".join(l for l in body.splitlines() if l.strip() and not l.startswith("---")))
            group_stem = shared
            gm = re.match(r"第(\d+)-(\d+)题", label)
            group_range = (int(gm.group(1)), int(gm.group(2))) if gm else (0, 0)
            continue
        # 若块内含子标题则跳过（由子块处理）
        if re.search(r"(?m)^###\s+第\d+题", body):
            continue
        qno = int(m_label.group(1))
        if not (group_range[0] <= qno <= group_range[1]):
            group_stem = ""
        lines = body.splitlines()
        opt_idx = next((i for i, l in enumerate(lines) if re.match(r"^-\s+\*\*[A-D]\.\*\*", l)), None)
        if opt_idx is None:
            continue
        stem = clean_text("\n".join(lines[:opt_idx]))
        if group_stem and len(stem) < 120 and not stem.startswith(group_stem[:30]):
            stem = group_stem + "\n" + stem
        options = {}
        for l in lines[opt_idx:]:
            om = re.match(r"^-\s+\*\*([A-D])\.\*\*\s*(.+)$", l.strip())
            if om:
                options[om.group(1)] = clean_text(om.group(2))
        am = re.search(r"\*\*(?:正确答案|答案)：([A-D]+(?:/[A-D]+)?)\*\*", body)
        answer = am.group(1) if am else ""
        pm = re.search(r"\*\*解析：\*\*\s*([\s\S]*?)(?=\n---|\Z)", body)
        analysis = clean_text(pm.group(1)) if pm else ""
        if not stem or len(options) < 4:
            continue
        seq += 1
        in_group = group_range[0] <= qno <= group_range[1] and group_range[1] > group_range[0]
        blank_no = f"({qno})" if in_group else ""
        group_blanks = [f"({n})" for n in range(group_range[0], group_range[1] + 1)] if in_group else []
        if in_group:
            stem = f"【共用题干 · 本组共 {len(group_blanks)} 空，本题只作答第 {blank_no} 空】\n" + stem
        sec = vmap.get(slug, {}).get(f"第{qno}题")
        ch_no = int(sec[0].split(".")[0]) if sec else 0
        sec_name = f"{sec[0]} {sec[1]}" if sec else "章节待核"
        qtype = "single"
        topics = choose_topics(ch_no, stem + " " + " ".join(options.values()) + " " + analysis, sec_name, qtype)
        docs.append({
            "id": f"T-{slug}-C{qno:02d}" + ("-A" if "回忆版A" in path.name else ""),
            "blankNo": blank_no,
            "groupBlanks": group_blanks,
            "type": qtype,
            "source": "历年真题",
            "verified": "清洗交叉校对版（非官方原件）",
            "year": slug[:4] + ("上半年" if "-h1-" in slug else "下半年"),
            "exam": path.stem.replace(".md", ""),
            "no": f"第{qno}题",
            "stem": stem,
            "options": options,
            "answer": answer,
            "analysis": analysis,
            "chapterNo": ch_no,
            "chapter": f"第{ch_no}章 {CHAPTERS.get(ch_no, '待核')}" if ch_no else "章节待核",
            "section": sec_name,
            "topics": topics,
            "kpIds": kp_ids_for(ch_no, stem + " " + " ".join(options.values())),
            "origin": "github.com/hongge-ai/ruankao-senior-architecture-designer",
            "alt": "回忆版A-65题" if "回忆版A" in path.name else "",
        })


def parse_case_or_essay(path: Path, slug: str, vmap: dict, docs: list, qtype: str):
    text = path.read_text(encoding="utf-8")
    if qtype == "case":
        parts = re.split(r"(?m)^##\s+(试题[一二三四五六七八九十]+(?:（[^）]*）)?(?:[：:].+)?)\s*$", text)
    else:
        parts = re.split(r"(?m)^##\s+(试题[一二三四五六七八九十]+[：:].+)\s*$", text)
    for i in range(1, len(parts), 2):
        title = parts[i].strip()
        body = parts[i + 1].strip()
        # 题面（参考答案之前）与参考答案分离
        am = re.search(r"###\s+参考答案与解析|###\s+参考答案|##\s+参考答案", body)
        stem_part = body[:am.start()] if am else body
        ans_part = body[am.start():] if am else ""
        stem_full = clean_text(title + "\n\n" + stem_part)
        analysis = clean_text(ans_part)
        # 去掉 frontmatter 残留
        key = title.split("：")[0].strip()
        qm = re.search(r"试题([一二三四五六七八九十]+)", title)
        qprefix = "试题" + qm.group(1) if qm else key
        sec = None
        for k, v in vmap.get(slug, {}).items():
            if k.startswith(qprefix) and (len(k) == len(qprefix) or k[len(qprefix)] in "（：:"):
                sec = v
                break
        ch_no = int(sec[0].split(".")[0]) if sec else 0
        sec_name = f"{sec[0]} {sec[1]}" if sec else "章节待核"
        topics = choose_topics(ch_no, stem_full + " " + analysis, sec_name, qtype)
        docs.append({
            "id": f"T-{slug}-{'A' if qtype == 'case' else 'E'}{(qm.group(1) if qm else key[-1])}",
            "type": qtype,
            "source": "历年真题",
            "verified": "清洗交叉校对版（含考生回忆，非官方原件）",
            "year": slug[:4] + ("上半年" if "-h1-" in slug else "下半年"),
            "exam": path.stem.replace(".md", ""),
            "no": title,
            "stem": stem_full,
            "options": {},
            "answer": "见参考答案与写作提纲",
            "analysis": analysis,
            "chapterNo": ch_no,
            "chapter": f"第{ch_no}章 {CHAPTERS.get(ch_no, '待核')}" if ch_no else "章节待核",
            "section": sec_name,
            "topics": topics,
            "kpIds": kp_ids_for(ch_no, stem_full),
            "origin": "github.com/hongge-ai/ruankao-senior-architecture-designer",
            "alt": "",
        })


def _local_field(b: str, name: str) -> str:
    """读取 '- 名称：' 字段；支持同行文本与后续缩进子项（多行「答案要点」）。"""
    m = re.search(rf"(?m)^- {re.escape(name)}：(.*)$", b)
    if not m:
        return ""
    parts = [m.group(1).strip()] if m.group(1).strip() else []
    for ln in b[m.end():].split("\n"):
        if ln.strip() == "":
            # 字段行尾的空行：尚未取到内容时继续等待缩进子项；已取到内容则结束
            if parts:
                break
            continue
        if re.match(r"^\s+- ", ln):
            parts.append(re.sub(r"^\s+- ", "", ln).strip())
        else:
            break
    return clean_text(" ".join(parts))


def _local_options(line: str) -> dict:
    """把 'A. xxx　B. xxx　C. xxx　D. xxx' 拆成 {'A':..,'B':..,'C':..,'D':..}。"""
    marks = list(re.finditer(r"(?<![A-Za-z0-9])([A-D])\s*[.．、]\s*", line))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(line)
        txt = clean_text(line[m.end():end].strip(" 　\t;；"))
        txt = re.sub(r"（(?:三空|两空|多空)共用）\s*$", "", txt).strip()
        if txt:
            out[m.group(1)] = txt
    return out


def parse_local(docs: list):
    """解析本地 24 篇 md 中的练习题（含知识点 ID、题型、选项、易错点）。

    注意：每日卡片的「★ 真题锚定」块与 Q 题块共用同一分隔符区域，若不截断会把
    锚定块的「- 选项 / - 答案」覆盖到 Q 题上（曾造成论文题答案变成单选字母）。
    这里在遇到 ★ 真题锚定 / 题号 T / 收尾章节标题时截断，保证字段归属正确。
    """
    files = sorted(LOCAL.rglob("*.md"))
    idx = 0
    skipped = []
    for p in files:
        s = p.read_text(encoding="utf-8")
        rel = p.relative_to(LOCAL).as_posix()
        m_date = re.search(r"(\d{4}-\d{2}-\d{2})", rel)
        date = m_date.group(1) if m_date else ""
        blocks = re.split(r"(?m)^\*\*题号\s*Q\d+\*\*\s*$", s)
        for b in blocks[1:]:
            b = b.strip()
            cut = re.search(r"(?m)^(?:\*\*★|\*\*题号\s*T\d|###\s|---\s*$)", b)
            if cut:
                b = b[:cut.start()].strip()
            def field(name):
                return _local_field(b, name)
            stem = field("题干")
            if not stem:
                continue
            idx += 1
            qid = f"L-{date or rel[:8]}-{idx:03d}"
            qtype_raw = field("题型")
            if "论文" in qtype_raw:
                qtype = "essay"
            elif "案例" in qtype_raw:
                qtype = "case"
            else:
                qtype = "single"
            opt_line = field("选项") or field("选项（第一空）")
            options = _local_options(opt_line) if opt_line else {}
            if qtype == "single":
                ans = clean_text(field("答案")).strip()
                # 客观题必须有完整 ABCD 四选项 + 单字母答案，否则宁缺毋滥，不生成残缺题
                if len(options) != 4 or not re.fullmatch(r"[A-D]", ans):
                    skipped.append((qid, "选项或答案不完整", len(options), ans))
                    continue
            elif qtype == "case":
                ans = field("答案要点") or field("答案")
            else:
                ans = field("答案（示例话术）") or field("答案要点") or field("答案")
            if not ans:
                skipped.append((qid, "答案为空", len(options), ""))
                continue
            analysis = "；".join(x for x in [field("解析"), field("易错点")] if x)
            kp = field("知识点ID")
            kps = re.findall(r"CH\d{2}-\d{2}", kp)
            ch_no = int(kps[0][2:4]) if kps else 0
            topics = choose_topics(ch_no, stem + " " + ans + " " + analysis, "", qtype)
            docs.append({
                "id": qid,
                "type": qtype,
                "source": "本地练习",
                "verified": "本地每日卡片自编（非真题）",
                "year": date or "本地",
                "exam": rel,
                "no": f"本地Q{idx}",
                "stem": stem,
                "options": options,
                "answer": ans,
                "analysis": analysis,
                "chapterNo": ch_no,
                "chapter": f"第{ch_no}章 {CHAPTERS.get(ch_no, '待核')}" if ch_no else "章节待核",
                "section": "本地知识点卡",
                "topics": topics,
                "kpIds": kps,
                "origin": "本地「软考架构师」资料（每日学习卡 Q 题，自编巩固题）",
                "alt": "",
            })
    if skipped:
        print("[parse_local] 跳过残缺题:", skipped)


TREND_BOOST = {
    "质量属性与架构评估": 1.35,
    "架构风格与架构设计": 1.30,
    "云原生与分布式": 1.50,
    "大数据与未来技术": 1.45,
    "数据库与数据架构": 1.25,
    "信息安全与安全架构": 1.25,
    "可靠性与架构演化": 1.15,
    "软件工程与项目管理": 1.10,
    "嵌入式系统": 1.05,
    "SOA与信息系统架构": 1.00,
    "计算机系统与硬件": 0.95,
    "网络与通信架构": 0.95,
    "标准知识产权与数学": 0.80,
    "论文写作": 1.10,
}
TOPIC_ADVICE = {
    "质量属性与架构评估": "必拿分核心：熟练 6 大质量属性场景识别、效用树、ATAM 敏感点/权衡点/风险点，案例与论文高频。",
    "架构风格与架构设计": "重点掌握分层/事件驱动/管道-过滤器/微内核/MVC/SOA/微服务/4+1 视图选型依据与取舍。",
    "云原生与分布式": "2026 上升最快：Kubernetes、Service Mesh、限流熔断降级、可观测性、弹性与成本权衡。",
    "大数据与未来技术": "新趋势重点：Lambda/Kappa、大模型 RAG/Agent 架构、AI 系统容错与数据合规。",
    "数据库与数据架构": "高频硬核：范式与事务隔离、索引与分片、Redis 缓存三高问题、分布式事务与最终一致性。",
    "信息安全与安全架构": "稳定高频：加解密与国密、BLP/Biba、访问控制、零信任、等保与安全架构设计。",
    "软件工程与项目管理": "题量最大：需求建模 UML、测试覆盖、软件过程、关键路径/PERT/风险与配置管理。",
    "可靠性与架构演化": "公式与战术并重：MTBF/MTTR/可用度、冗余容错、架构演化原则与大型网站演进。",
    "嵌入式系统": "专项突破：RTOS 实时性、抢占调度、BSP/HAL、总线与嵌入式软件架构设计。",
    "计算机系统与硬件": "基础计算题：流水线吞吐/加速比、Cache 命中率、存储与 I/O、操作系统调度与死锁。",
    "SOA与信息系统架构": "概念与标准：SOA/ESB/Web Service 协议栈、ERP/CRM/SCM、企业架构与数据集成。",
    "网络与通信架构": "协议与计算：OSI/TCP-IP、网络切片、SDN、奈奎斯特/香农与数据通信基础。",
    "标准知识产权与数学": "性价比模块：著作权归属、标准编号、图论与运筹、英语专业词汇。",
    "论文写作": "提前备 2–3 个真实项目素材，按「背景—问题—决策—权衡—量化效果」成文。",
}


def _dk_norm(s):
    """与 build_desktop_bank.norm 一致的去噪，用于桌面题库与现有题的重复匹配。"""
    s = re.sub(r"<[^>]+>", "", str(s or ""))
    s = re.sub(r"【共用题干[^】]*】", "", s)
    for t in ("（请作答此空）", "(请作答此空)", "（本题）", "(本题)",
              "（____）", "(____)", "（  ）", "（ ）", "[图示/表格，见原题]", "[原题含图]"):
        s = s.replace(t, "")
    s = re.sub(r"[（(]\s*\d+\s*[）)]", "", s)
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[，。、；：？！,.;:?!\-—\[\]【】()（）\"“”‘’'/\\~～·]", "", s)
    return s


def _dk_grams(s, n=3):
    s = _dk_norm(s)
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def apply_desktop_override(uniq):
    """以用户本地文件夹导出的题库为准：重复的覆盖，其余全量补充。

    - 仅对客观题做一对一高相似（>=0.85）覆盖，避免把「同一共用题干的不同空」错配；
    - 覆盖保留原 id / source / year / exam / 章节映射，维持试卷 ids 与本机进度不失效；
    - 案例/论文分问题与库内整题粒度不同，不覆盖整题，一律作为新题入库；
    - 覆盖后清除 answerPending / analysisSource（本地文件夹已有明确答案与原题库解析）。
    """
    p = ROOT / "专项_桌面题库.json"
    if not p.exists():
        return {"total": 0, "matched": 0, "added": 0}
    desktop = json.loads(p.read_text(encoding="utf-8"))
    obj_bank = [b for b in uniq if b["type"] == "single"]
    inv = defaultdict(set)
    gs, gos = {}, {}
    for pos, b in enumerate(obj_bank):
        g = _dk_grams(b["stem"])
        gs[pos] = g
        gos[pos] = _dk_grams(" ".join((b.get("options") or {}).values()))
        for x in g:
            inv[x].add(pos)

    def sim(a, b):
        return len(a & b) / min(len(a), len(b)) if a and b else 0

    pairs = []
    for di, d in enumerate(desktop):
        if d["type"] != "single":
            continue
        g = _dk_grams(d["stem"])
        go = _dk_grams(" ".join(d["options"].values()))
        cand = Counter()
        for x in g:
            cand.update(inv.get(x, ()))
        best, score = None, 0
        for pos, _ in cand.most_common(30):
            s = 0.7 * sim(g, gs[pos]) + 0.3 * sim(go, gos[pos])
            if s > score:
                score, best = s, pos
        if score >= 0.85:
            pairs.append((score, di, best))
    pairs.sort(reverse=True)
    used_b, used_d, match = set(), set(), {}
    for s, di, bi in pairs:
        if bi in used_b or di in used_d:
            continue
        used_b.add(bi)
        used_d.add(di)
        match[di] = bi

    for di, bi in match.items():
        d, b = desktop[di], obj_bank[bi]
        for k in ("stem", "options", "answer", "analysis", "verified", "origin",
                  "originQid", "originFile", "blankNo", "groupBlanks", "examSubject", "originType"):
            b[k] = d[k]
        b.pop("answerPending", None)
        b.pop("analysisSource", None)
        b["desktopOverride"] = True

    added = 0
    for di, d in enumerate(desktop):
        if di in match:
            continue
        uniq.append(dict(d))
        added += 1
    return {"total": len(desktop), "matched": len(match), "added": added,
            "file": p.name}


def build_focus(questions):
    recent = {"2024上半年", "2024下半年", "2025上半年", "2025下半年"}
    tp_hist, tp_recent = Counter(), Counter()
    ch_hist, ch_recent = Counter(), Counter()
    for q in questions:
        is_recent = q.get("year") in recent
        if q.get("source") == "历年真题":
            for t in q.get("topics", []):
                tp_hist[t] += 1
                if is_recent:
                    tp_recent[t] += 1
            if q.get("chapterNo"):
                ch_hist[q["chapterNo"]] += 1
                if is_recent:
                    ch_recent[q["chapterNo"]] += 1
    max_h = max(tp_hist.values()) or 1
    max_r = max(tp_recent.values()) or 1
    ranked = []
    for t, n in tp_hist.items():
        score = round((0.55 * n / max_h + 0.30 * tp_recent[t] / max_r + 0.15 * TREND_BOOST.get(t, 1.0) / 1.5) * 100, 1)
        ranked.append({"topic": t, "hist": n, "recent": tp_recent[t], "boost": TREND_BOOST.get(t, 1.0), "score": score, "advice": TOPIC_ADVICE.get(t, "")})
    ranked.sort(key=lambda x: -x["score"])
    ch_ranked = [{"chapterNo": c, "chapter": CHAPTERS.get(c, ""), "hist": n, "recent": ch_recent[c]} for c, n in ch_hist.most_common()]
    return {
        "updated": "2026-12-23",
        "textbook": "《系统架构设计师教程（第2版）》（清华大学出版社，2022-11 出版，2023 上半年启用，20 章 712 页）；截至 2026-12 官方未发布改版通知，仍为现行指定教材。",
        "trend": "2026 年考情：全面机考；命题从知识识记转向工业化场景下的架构决策与权衡；AI 大模型、云原生（K8s/Service Mesh/Serverless）、DDD、零信任、可观测性、Redis/Kafka 分布式治理权重上升；案例平均通过率偏低，论文强调真实项目与量化效果。",
        "caveat": "2016—2025 公开真题多来自考生回忆与第三方交叉校对，非官方原卷；2016—2022 卷解析较完整，2023—2025 部分仅含答案。自编题已明确标注「自编拓展·2026新趋势」，不冒充真题。",
        "topicRanking": ranked,
        "chapterRanking": ch_ranked,
    }


def build_papers(questions, cfg):
    """按出卷评审团设定的配比从题库确定性抽题；同 uniqueGroup 内不重复。"""
    used_groups, out = {}, []
    for p in cfg["papers"]:
        g = p.get("uniqueGroup", p["id"])
        used = used_groups.setdefault(g, set())
        sel = p["select"]
        pool = [q for q in questions
                if q["type"] in sel["types"] and q["source"] in sel["sources"]
                and (not sel.get("chapters") or q["chapterNo"] in sel["chapters"])
                and not q.get("answerPending")
                and q["id"] not in used]
        rng = random.Random(sel.get("seed", 1))
        if sel.get("caseCount") or sel.get("essayCount"):
            c = [q for q in pool if q["type"] == "case"]
            e = [q for q in pool if q["type"] == "essay"]
            picked = rng.sample(c, min(sel.get("caseCount", 0), len(c))) + rng.sample(e, min(sel.get("essayCount", 0), len(e)))
        else:
            picked = rng.sample(pool, min(p["count"], len(pool)))
        ids = [q["id"] for q in picked]
        used.update(ids)
        item = {k: v for k, v in p.items() if k != "select"}
        item["ids"] = ids
        item["count"] = len(ids)   # 与实际抽到的题数一致，避免展示误导
        item["actualCount"] = len(ids)
        out.append(item)
    return out


def main():
    vmap = parse_verification()
    docs = []
    for p in sorted(CLEAN.glob("*综合知识*.md")):
        year = re.search(r"(\d{4})年", p.name).group(1)
        half = "h1" if "上半年" in p.name else "h2"
        slug = f"{year}-{half}-comprehensive"
        parse_comprehensive(p, slug, vmap, docs)
    for p in sorted(CLEAN.glob("*案例分析.md")):
        year = re.search(r"(\d{4})年", p.name).group(1)
        half = "h1" if "上半年" in p.name else "h2"
        parse_case_or_essay(p, f"{year}-{half}-case-analysis", vmap, docs, "case")
    for p in sorted(CLEAN.glob("*论文.md")):
        year = re.search(r"(\d{4})年", p.name).group(1)
        half = "h1" if "上半年" in p.name else "h2"
        parse_case_or_essay(p, f"{year}-{half}-essay", vmap, docs, "essay")
    parse_local(docs)

    guides = {}
    pattern_guide = {}
    extra_items = []
    for p in [EXTRA, *sorted(ROOT.glob("专项_*.json"))]:
        if not p.exists() or p.name in ("专项_AI辅助解析.json", "专项_桌面题库.json"):
            continue
        obj = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(obj, dict):
            if "designPatterns" in obj:
                extra_items.extend(obj["designPatterns"])
                pattern_guide = obj.get("patternGuide", {})
            elif "flashcards" in obj:
                pass  # 速记与导图单独作为 materials 输出到站点
            else:
                guides.update(obj)
            continue
        extra_items.extend(obj)
    KNOWN_SOURCES = {"历年真题", "本地练习", "自编拓展·2026新趋势", "自编拓展·AI新技术",
                     "自编拓展·精细考点", "自编拓展·计算与薄弱章节", "自编拓展·设计模式",
                     "自编拓展·目录补缺", "本地模拟卷·希赛摸底", "本地案例模拟题",
                     "公开免费资源整理·自编", "桌面题库·用户本地导出"}
    for q in extra_items:
            if q.get("source") not in KNOWN_SOURCES:
                q["originDetail"] = q.get("source", "")
                q["source"] = "机构/本地资料补充"
            q.setdefault("source", "自编拓展·2026新趋势")
            q.setdefault("verified", "自编拓展（非真题）")
            q.setdefault("origin", "结合 2026 考情与教材知识点自编")
            if q.get("originDetail"):
                q["origin"] = q["originDetail"] + " · " + q["origin"]
            q.setdefault("year", "2026自编")
            q.setdefault("exam", q.get("originDetail", "专项拓展题库"))
            q.setdefault("no", "")
            q.setdefault("options", {})
            q.setdefault("analysis", "")
            q.setdefault("chapterNo", 0)
            q.setdefault("chapter", f"第{q['chapterNo']}章 {CHAPTERS.get(q['chapterNo'], '综合')}" if q.get("chapterNo") else "综合专题")
            q.setdefault("section", "自编拓展")
            q.setdefault("kpIds", [])
            q.setdefault("alt", "")
            if not q.get("topics"):
                q["topics"] = choose_topics(q.get("chapterNo", 0), q.get("stem", ""), "", q["type"])
            docs.append(q)

    # 去重（同类型+同题干）
    seen = set()
    uniq = []
    for d in docs:
        key = (d["type"], d["exam"], d["no"]) if d["source"] == "历年真题" else (d["type"], re.sub(r"\s+", "", d["stem"])[:120])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(d)

    # 公开回忆版中「正确答案：待核」的题：不编造答案、不参与判分/组卷/模拟考，只保留辨析价值
    PENDING_NOTE = ("⚠️ 本题公开考生回忆版的标准答案待核（题面或选项存在异文、或多选项均可判错），"
                    "清洗稿原样标注「正确答案：待核」，核查记录亦列出争议依据。本题库不编造答案，"
                    "不参与自动判分、组卷与模拟考；仅供辨析题面与考点方向，请以官方教程第 2 版与官方渠道核实，勿据此背答案。")
    for d in uniq:
        if d["type"] in ("single", "multi", "calc") and (
                not str(d.get("answer", "")).strip() or "待核" in str(d.get("answer", ""))):
            d["answer"] = ""
            d["answerPending"] = True
            d["analysis"] = (d.get("analysis", "") + " " + PENDING_NOTE).strip()

    # 合并 AI 辅助解析：只填原清洗稿缺解析的题，并逐题保留来源标注
    ai_path = ROOT / "专项_AI辅助解析.json"
    ai_map = json.loads(ai_path.read_text(encoding="utf-8")) if ai_path.exists() else {}
    for x in uniq:
        item = ai_map.get(x["id"])
        if item and not str(x.get("analysis", "")).strip():
            x["analysis"] = item["analysis"]
            x["analysisSource"] = item["source"]

    # 以用户本地文件夹题库为准：重复题覆盖、其余全量补入
    desktop_stat = apply_desktop_override(uniq)
    dq = json.loads((ROOT / "专项_桌面题库.json").read_text(encoding="utf-8")) if desktop_stat["total"] else []
    want = {str(x["originQid"]) for x in dq}
    got = {str(x["originQid"]) for x in uniq if x.get("originQid")}
    assert want <= got, f"桌面题库漏题 {len(want - got)} 道: {sorted(want - got)[:10]}"
    ids = [x["id"] for x in uniq]
    dup = [k for k, v in Counter(ids).items() if v > 1]
    if dup:
        for k in dup[:3]:
            print("DUP", k, [(x.get("source"), x.get("originQid"), x.get("desktopOverride")) for x in uniq if x["id"] == k])
    assert not dup, f"题库存在重复 id {len(dup)} 个: {dup[:20]}"
    desktop_stat["missing"] = len(want - got)
    desktop_stat["uniqueQids"] = len(got)

    # 统一标注软考高级三科归属：综合知识 / 案例分析 / 论文
    SUBJECT_OF_TYPE = {
        "single": "综合知识", "multi": "综合知识", "fill": "综合知识", "calc": "综合知识",
        "case": "案例分析", "essay": "论文",
    }
    for d in uniq:
        d["examSubject"] = SUBJECT_OF_TYPE.get(d["type"], "综合知识")

    stats = {
        "total": len(uniq),
        "byType": dict(Counter(d["type"] for d in uniq)),
        "byExamSubject": dict(Counter(d["examSubject"] for d in uniq)),
        "bySource": dict(Counter(d["source"] for d in uniq)),
        "byYear": dict(sorted(Counter(d["year"] for d in uniq).items())),
        "byTopic": dict(Counter(t for d in uniq for t in d["topics"]).most_common()),
        "byChapter": dict(sorted(Counter(d["chapterNo"] for d in uniq if d["chapterNo"]).items())),
        "withAnalysis": sum(1 for d in uniq if d["analysis"]),
        "vmapSlugs": len(vmap),
        "vmapKeys": sum(len(v) for v in vmap.values()),
        "mapped": sum(1 for d in uniq if d["chapterNo"]),
        "desktop": desktop_stat,
    }
    cfg_path = ROOT / "专项_模拟试卷.json"
    paper_cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    exam_papers = build_papers(uniq, paper_cfg) if paper_cfg else []

    DATA_OUT.write_text(json.dumps({
        "stats": stats, "chapters": CHAPTERS,
        "topics": [x[0] for x in TOPIC_RULES],
        "focus": build_focus(uniq),
        "guides": guides,
        "patternGuide": pattern_guide,
        "materials": json.loads((ROOT / "专项_速记与导图.json").read_text(encoding="utf-8")) if (ROOT / "专项_速记与导图.json").exists() else {},
        "committeeNote": paper_cfg.get("committeeNote", ""),
        "examPapers": exam_papers,
        "roadmap": paper_cfg.get("roadmap", {}),
        "questions": uniq,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print("written", DATA_OUT, DATA_OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
