#!/bin/bash
# 本地重建 HTML 后，同步部署产物并触发 GitHub Pages 云端部署
set -e
cd "$(dirname "$0")"
python3 build_question_bank.py
python3 render_question_bank.py
python3 build_site.py
# render_question_bank.py 会直接生成根目录与 docs/ 两套网页版（index.html + assets/）及离线单文件
cp "软考架构师备考资料.html" docs/notes.html
cp "软考架构师备考资料.html" notes.html
git add docs .github assets index.html notes.html "软考架构师刷题题库.html" "软考架构师备考资料.html" render_question_bank.py build_site.py update_pages.sh
git commit -m "chore: 同步题库 HTML 并触发 Pages 部署" || { echo "无变更，跳过提交"; exit 0; }
git push origin main
