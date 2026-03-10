#!/bin/sh
git add .
git diff --cached --quiet && echo "NO_CHANGES" && exit 0
git commit -m "workspace backup $(date +%Y-%m-%d)"
git push origin main
