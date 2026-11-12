#!/usr/bin/env bash
# ---
# title: locate
# description: 키워드로 practice와 content_data를 grep하거나 --tree로 디렉터리 구조를 보여주는 원문 역추적기
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-11-06'
# updated_date: '2026-11-06'
# ---
# 실습 과제 및 원문 페이지(content_data/) 역추적 네비게이터
set -euo pipefail
query="${1:---tree}"
if [ "$query" = "--tree" ]; then
  find practice content_data -maxdepth 4 2>/dev/null | sort
else
  grep -rn "$query" practice content_data 2>/dev/null || true
fi
