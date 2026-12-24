#!/usr/bin/env python3
"""把用户本地导出的题库（/Users/peng/Desktop/系统架构设计师题）转成标准题库题目。

源文件是题库接口导出的 JSON（扩展名为 .txt）：
    {"msg":"成功","status":0,"data":{"data":{"question":[...]}}}
题目字段：question_id / question_title / option / answer / analyze / material_text /
          show_type_name / new_parent_id / sort_son ...

产出 专项_桌面题库.json，供 build_question_bank.py 做「以本地文件夹为准」的覆盖合并。
每题带 originQid / originFile，便于逐题校验是否全部入库。
"""
from __future__ import annotations

import html
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from build_question_bank import CHAPTERS, choose_topics

ROOT = Path(__file__).resolve().parent
SRC = Path("/Users/peng/Desktop/系统架构设计师题")
OUT = ROOT / "专项_桌面题库.json"
SOURCE = "桌面题库·用户本地导出"
VERIFIED = "用户本地题库导出（以原文件答案为准；含原题库解析，非官方原卷）"

# 软考高级三科分类：把桌面导出按原始题型拆分，避免选择题/案例/论文混在一起
ORIGIN_TYPES = {
    "单选题": ("单选", "综合知识"),
    "完形类单选题": ("单选", "综合知识"),
    "[材料型]问答题": ("案例", "案例分析"),
    "问答题": ("案例", "案例分析"),
    "论文题": ("论文", "论文"),
}
SOURCE_BY_SUBJECT = {
    "综合知识": SOURCE + "·单选",
    "案例分析": SOURCE + "·案例",
    "论文": SOURCE + "·论文",
}


IMAGE_MANIFEST_PATH = ROOT / "assets" / "question-images" / "manifest.json"
try:
    IMAGE_MANIFEST = json.loads(IMAGE_MANIFEST_PATH.read_text(encoding="utf-8"))
except (OSError, ValueError):
    IMAGE_MANIFEST = {}


def image_token(match) -> str:
    """保留原图位置；下载成功引用本地图，失败保留可点击的原地址。"""
    tag = match.group(0)
    src_m = re.search(r'\bsrc\s*=\s*["\']([^"\']+)', tag, re.I)
    alt_m = re.search(r'\b(?:alt|title)\s*=\s*["\']([^"\']*)', tag, re.I)
    src = html.unescape(src_m.group(1)) if src_m else ""
    alt = html.unescape(alt_m.group(1)) if alt_m else "题目原图"
    if "ueditor" in src and "spacer.gif" in src:
        return ""  # 编辑器透明占位图，不属于题目内容。
    info = IMAGE_MANIFEST.get(src, {})
    local = info.get("src", "")
    if local and info.get("status") in {"ok", "cached"} and (ROOT / local).exists():
        return "\n[[IMG:" + local + "|" + alt + "]]\n"
    return "\n[[IMGFAIL:" + src + "|" + alt + "]]\n"


def h2t(s) -> str:
    """HTML 片段转可读文本；原图转换为页面可还原的图片标记。"""
    if not s:
        return ""
    # 部分导出字段把 HTML 属性引号二次转义为 \"，需先还原再识别图片。
    s = html.unescape(str(s)).replace('\\"', '"')
    s = re.sub(r"<img\b[^>]*>", image_token, s, flags=re.I)
    s = re.sub(r"<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ").replace("\u3000", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def norm(s) -> str:
    """去噪题干，用于与现有题库做重复匹配。"""
    s = h2t(s)
    s = re.sub(r"\[\[(?:IMG|IMGFAIL):[^\]]*\]\]", "", s)
    s = re.sub(r"【共用题干[^】]*】", "", s)
    for t in ("（请作答此空）", "(请作答此空)", "（请作答此空 ）", "（本题）", "(本题)",
              "（____）", "(____)", "（  ）", "（ ）", "[图示/表格，见原题]", "[原题含图]"):
        s = s.replace(t, "")
    s = re.sub(r"[（(]\s*\d+\s*[）)]", "", s)   # 题号空（63）等统一抹掉
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[，。、；：？！,.;:?!\-—\[\]【】()（）\"“”‘’'/\\~～·]", "", s)
    return s


def grams(s, n=3):
    s = norm(s)
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def parse_file_meta(name: str):
    """返回 (year, exam, chapterNo, chapter, section)。"""
    stem = name[:-4] if name.endswith(".txt") else name
    m = re.match(r"^第(\d+)章", stem)
    if m:
        ch = int(m.group(1))
        if 1 <= ch <= 20:
            return "桌面题库·章节练习", stem, ch, f"第{ch}章 {CHAPTERS.get(ch,'综合')}", stem
        return "桌面题库·章节练习", stem, 0, "综合专题", stem
    y = re.search(r"(\d{4})年(\d{1,2})月", stem)
    if y:
        year, month = y.group(1), int(y.group(2))
        half = "上半年" if month <= 6 else "下半年"
        return f"{year}{half}", stem, 0, "综合专题", stem
    return "桌面题库", stem, 0, "综合专题", stem


def main():
    files = sorted(SRC.glob("*.txt"))
    raw = []
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        qs = (d.get("data") or {}).get("data", {}).get("question") or []
        for q in qs:
            q["__file"] = f.name
            raw.append(q)

    # 同一 question_id 会被导出到多个文件（年份卷 + 章节卷）：按 ID 去重，
    # 内容有差异时保留答案更完整的一版，并在 origin 登记其它来源文件，便于追溯
    seen = {}
    for q in raw:
        k = str(q["question_id"])
        if k not in seen:
            q["__alsoIn"] = []
            seen[k] = q
            continue
        old = seen[k]
        new_ans = " ".join(str(a) for a in (q.get("answer") or []))
        old_ans = " ".join(str(a) for a in (old.get("answer") or []))
        if len(new_ans) > len(old_ans):
            q["__alsoIn"] = [x for x in [old["__file"], *old.get("__alsoIn", [])] if x != q["__file"]]
            seen[k] = q
        else:
            old["__alsoIn"].extend(x for x in [q["__file"]] if x not in old["__alsoIn"])
    print("原始", len(raw), "跨文件去重后", len(seen))
    raw = list(seen.values())

    # 共用题干多空题分组：
    # A) new_parent_id 相同的父子题组（含 sort_son=0 的父题）
    # B) 题干里用「（本题）/（请作答此空）」标当前空、但彼此独立的题，按去标记后的题干归组
    groups = defaultdict(list)
    for q in raw:
        if q.get("option"):
            groups[str(q.get("new_parent_id") or q.get("question_id"))].append(q)
    cloze_info = {}
    for gid, g in groups.items():
        if len(g) < 2:
            continue
        g = sorted(g, key=lambda x: int(x.get("sort_son") or 0))
        nums = [f"({i + 1})" for i in range(len(g))]
        for x, num in zip(g, nums):
            cloze_info[str(x["question_id"])] = (num, nums)
    mark_groups = defaultdict(list)
    mark_pat = r"[（(]\s*(?:本题|请作答此空)\s*[）)]"
    for q in raw:
        if not q.get("option") or str(q["question_id"]) in cloze_info:
            continue
        t = h2t(q.get("question_title"))
        if re.search(mark_pat, t):
            mark_groups[norm(re.sub(mark_pat, "（ ）", t))].append(q)
    for key, g in mark_groups.items():
        if len(g) < 2:
            continue
        g = sorted(g, key=lambda x: int(str(x["question_id"])) if str(x["question_id"]).isdigit() else 0)
        nums = [f"({i + 1})" for i in range(len(g))]
        for x, num in zip(g, nums):
            cloze_info[str(x["question_id"])] = (num, nums)

    out = []
    anomalies = []
    for q in raw:
        qid = str(q["question_id"])
        fname = q["__file"]
        year, exam, ch_no, chapter, section = parse_file_meta(fname)
        show = str(q.get("show_type_name") or "")
        origin_label, exam_subject = ORIGIN_TYPES.get(show, ("", ""))
        if not exam_subject:
            exam_subject = "论文" if "论文" in (exam + section) else ("综合知识" if q.get("option") else "案例分析")
            origin_label = {"综合知识": "单选", "案例分析": "案例", "论文": "论文"}[exam_subject]
        source = SOURCE_BY_SUBJECT[exam_subject]
        title = h2t(q.get("question_title"))
        material = h2t(q.get("material_text"))
        if qid in cloze_info:
            num, nums = cloze_info[qid]
            # 「（本题）/（请作答此空）」标出当前空，统一成可高亮的空号
            title = re.sub(r"[（(]\s*(?:本题|请作答此空)\s*[）)]", num, title)
        else:
            num, nums = "", []
            title = re.sub(r"[（(]\s*(?:本题|请作答此空)\s*[）)]", "(1)", title)
        stem = (material + "\n\n" + title).strip() if material else title

        options = {}
        for i, o in enumerate(q.get("option") or []):
            options["ABCD"[i]] = h2t(o)

        if options:
            qtype = "single"
            ans_raw = h2t((q.get("answer") or [""])[0]).strip()
            answer = ans_raw if re.fullmatch(r"[ABCD]", ans_raw) else ""
            analyze = h2t(q.get("analyze"))
            if analyze in ("无", "略", "见解析", "请看解析"):
                analyze = ""
            if not answer:
                anomalies.append((qid, fname, "客观题答案非单字母", ans_raw[:60]))
        else:
            qtype = "essay" if show == "论文题" else "case"
            analyze = h2t(q.get("analyze"))
            if analyze in ("无", "略", "见解析", "请看解析"):
                analyze = ""
            ref_answer = "\n".join(h2t(a) for a in (q.get("answer") or []) if h2t(a)).strip()
            # 主观题的参考答案常含原题图片；题库页面只渲染 analysis，
            # 因此把参考答案（连同 [[IMG:...]] 标记）并入 analysis，避免图片与答案丢失。
            parts = ([analyze] if analyze else []) + ([("【参考答案】\n" if analyze else "") + ref_answer] if ref_answer else [])
            analyze = "\n\n".join(parts)
            answer = "见解析 / 参考答案" if analyze else ""
            if not analyze:
                anomalies.append((qid, fname, "主观题答案为空", ""))

        if not stem:
            anomalies.append((qid, fname, "题干为空", ""))
        if "[[IMGFAIL:" in (stem + analyze + " ".join(options.values())):
            stem += "\n\n⚠️ 部分原图未能从原地址下载，可点击图片占位中的「查看原图」；其余图形已保存在本地。"

        topics = choose_topics(ch_no, stem, section, qtype)
        out.append({
            "id": f"D-{qid}",
            "type": qtype,
            "source": source,
            "examSubject": exam_subject,
            "originType": show,
            "verified": VERIFIED,
            "year": year,
            "exam": exam,
            "no": f"Q{q.get('index') or qid}",
            "stem": stem,
            "options": options,
            "answer": answer,
            "analysis": analyze,
            "chapterNo": ch_no,
            "chapter": chapter,
            "section": section,
            "topics": topics,
            "kpIds": [],
            "origin": (f"用户本地题库导出：{fname} · question_id={qid}"
                       + (" · 也见于：" + "、".join(q.get("__alsoIn", [])) if q.get("__alsoIn") else "")),
            "originQid": qid,
            "originFile": fname,
            "alt": "",
            "blankNo": num,
            "groupBlanks": nums,
        })

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("源文件", len(files), "题目", len(out), "输出", OUT, OUT.stat().st_size, "bytes")
    print("题型", dict(Counter(x["type"] for x in out)))
    print("三科", dict(Counter(x["examSubject"] for x in out)))
    print("来源", dict(Counter(x["source"] for x in out)))
    print("原始题型", dict(Counter(x["originType"] for x in out)))
    print("章节", dict(sorted(Counter(x["chapterNo"] for x in out).items())))
    print("有选项", sum(1 for x in out if x["options"]), "有解析", sum(1 for x in out if x["analysis"]))
    print("多空组题", sum(1 for x in out if x["blankNo"]), "含材料", sum(1 for x in out if "[原题含图" not in x["stem"] and "\n\n" in x["stem"]))
    print("异常", len(anomalies))
    for a in anomalies[:15]:
        print("  ", a)


if __name__ == "__main__":
    main()
