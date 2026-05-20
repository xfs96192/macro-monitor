#!/usr/bin/env bash
# 一键更新宏观监测系统数据
set -e

ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$ROOT"

PY=${PY:-/opt/homebrew/bin/python3.11}

echo "==> [1/3] 拉取宏观指标..."
$PY data/fetch_macro.py

echo "==> [2/3] 拉取市场标的..."
$PY data/fetch_markets.py

echo "==> [3/3] 计算特征并生成 JSON..."
$PY data/compute_features.py

echo "✓ 数据更新完成。"
echo "→ 启动前端: cd frontend && npm run dev -- --host"
