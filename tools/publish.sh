#!/bin/sh
# 更新网页：先把改动提交好，再在项目根目录跑 sh tools/publish.sh
set -e
[ -z "$(git status --porcelain)" ] || { echo '还有没提交的改动'; exit 1; }
python3 tools/stamp.py
if [ -n "$(git status --porcelain index.html)" ]; then git add index.html; git commit -q --amend --no-edit; fi
# gh-pages：web/ 的内容，入口页换成带指纹的
export GIT_INDEX_FILE=build/pages.index; rm -f "$GIT_INDEX_FILE"
git read-tree main:web
git update-index --add --cacheinfo 100644 "$(git hash-object -w build/pages/index.html)" index.html
T=$(git write-tree); unset GIT_INDEX_FILE
C=$(git log -1 --format=%B main | git commit-tree "$T" -p "$(git rev-parse gh-pages)")
git update-ref refs/heads/gh-pages "$C"
git push origin main gh-pages
