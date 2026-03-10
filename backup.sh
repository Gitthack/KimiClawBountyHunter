#!/bin/sh
git add .
git commit -m "workspace backup $(date +%Y-%m-%d)" || true
git push origin main
