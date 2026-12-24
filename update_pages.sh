#!/bin/bash
# 本地重建 HTML 后，同步部署产物并触发 GitHub Pages 云端部署
set -e
cd "$(dirname "$0")"
if [ -d "/Users/peng/Desktop/系统架构设计师题" ]; then
  python3 download_question_images.py
  python3 build_desktop_bank.py
fi
python3 build_question_bank.py
python3 render_question_bank.py
python3 build_site.py
# render_question_bank.py 会直接生成根目录与 docs/ 两套网页版（index.html + assets/）及离线单文件
cp "软考架构师备考资料.html" docs/notes.html
cp "软考架构师备考资料.html" notes.html
git add -A
git commit -m "chore: 同步题库 HTML 并触发 Pages 部署" || { echo "无变更，跳过提交"; exit 0; }
git push origin main
