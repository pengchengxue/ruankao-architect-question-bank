#!/usr/bin/env python3
"""下载桌面 API 导出中的题目原图到本地资源目录，并记录失败地址。

原图版权归原题库/原作者所有，仅用于个人备考离线阅读，不改变答案与题目内容。
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = Path("/Users/peng/Desktop/系统架构设计师题")
OUT = ROOT / "assets" / "question-images"
MANIFEST = OUT / "manifest.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://www.51cto.com/",
}


def collect_urls():
    urls = set()
    for f in sorted(SRC.glob("*.txt")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        def strings(value):
            if isinstance(value, str):
                yield value
            elif isinstance(value, list):
                for item in value:
                    yield from strings(item)
            elif isinstance(value, dict):
                for item in value.values():
                    yield from strings(item)
        for q in (data.get("data") or {}).get("data", {}).get("question") or []:
            for value in strings(q):
                value = html.unescape(value).replace('\\"', '"')
                urls.update(html.unescape(src) for src in re.findall(
                    r'<img\b[^>]*?\bsrc\s*=\s*["\']([^"\']+)', value, re.I))
    return sorted(urls)


def filename(url):
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]
    tail = url.split("?", 1)[0].rsplit("/", 1)[-1]
    ext = Path(tail).suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp"}:
        ext = ".png"
    return digest + ext


def download(url):
    path = OUT / filename(url)
    if path.exists() and path.stat().st_size > 100:
        return url, str(path.relative_to(ROOT)), "cached", path.stat().st_size
    headers = dict(HEADERS)
    if "docs.qq.com" in url:
        headers["Referer"] = "https://docs.qq.com/"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            body = response.read()
            content_type = (response.headers.get("Content-Type") or "").lower()
        is_image = body.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"RIFF", b"BM")) or body.lstrip().startswith(b"<svg")
        if not is_image or len(body) < 100:
            # UEditor 的 1px spacer.gif 不是题目内容，无需保存。
            if "spacer.gif" in url:
                return url, "", "skipped:spacer", len(body)
            return url, "", "invalid:" + content_type, len(body)
        # 内容哈希校验，避免把错误页保存为图片。
        actual = hashlib.sha256(body).hexdigest()
        if path.exists() and path.stat().st_size == len(body):
            return url, str(path.relative_to(ROOT)), "cached", len(body)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_bytes(body)
        tmp.replace(path)
        (path.with_suffix(path.suffix + ".sha256")).write_text(actual, encoding="ascii")
        return url, str(path.relative_to(ROOT)), "ok", len(body)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return url, "", str(exc), 0


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    urls = collect_urls()
    print("发现图片地址", len(urls))
    results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for i, result in enumerate(pool.map(download, urls), 1):
            results.append(result)
            if i % 50 == 0:
                print("已处理", i)
    manifest = {}
    for url, path, status, size in results:
        manifest[url] = {"src": path, "status": status, "bytes": size}
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = sum(1 for r in results if r[2] in {"ok", "cached"})
    print("成功", ok, "失败", len(results) - ok, "总字节", sum(r[3] for r in results))
    for url, path, status, size in results:
        if status not in {"ok", "cached"}:
            print("失败", status, url)


if __name__ == "__main__":
    main()
