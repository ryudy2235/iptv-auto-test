#!/bin/bash
# 부팅 안정성 테스트 실행 스크립트

echo "=========================================="
echo " IPTV 부팅 안정성 테스트 시작"
echo "=========================================="

# 프로젝트 루트로 이동
cd "$(dirname "$0")/.."

# 테스트 실행 (Allure 리포트 포함)
pytest tests/test_boot_stability.py \
    -v \
    --tb=short \
    --alluredir=reports/allure-results \
    2>&1 | tee logs/test_run.log

echo ""
echo "=========================================="
echo " 테스트 완료"
echo " 로그: logs/test_run.log"
echo " 리포트: allure serve reports/allure-results"
echo "=========================================="
