#!/bin/bash
# Render が使う起動スクリプト（Flask を本番用に動かす）
gunicorn bot:app --bind 0.0.0.0:$PORT --timeout 120


