# IPTV STB Test Automation Framework

IPTV 셋톱박스(Android OS 기반) QA 업무의 반복 회귀 테스트를 자동화하기 위해
개인적으로 구축한 테스트 자동화 프레임워크입니다.

pytest 기반으로 테스트를 구성하고, 캡처보드로 수집한 화면을 OpenCV(cv2) 기반
이미지 분석으로 판정하며, Allure를 통해 실행 결과를 리포트로 시각화합니다.

## 아키텍처

- **Drivers**: 캡처보드 영상 입력, ADB 명령 등 디바이스/하드웨어와의 저수준 연결 담당
- **Controllers**: 리모컨 입력, 채널 전환 등 디바이스 조작 로직
- **Verifiers**: 캡처된 화면을 기준 이미지와 비교(SSIM/ROI/HSV)해 정상 여부 판정
- **Tests**: pytest 기반 테스트 케이스, 위 레이어들을 조합해 시나리오 실행

## 이미지 비교(OpenCV) 기반 검증을 도입한 이유

AV 신호 끊김으로 인한 블랙 스크린은 UI element로 확인할 수 있는 영역이 아니라,
화면 자체의 영상 신호 상태를 판단해야 하는 문제입니다. 이를 위해 캡처보드로
화면을 캡처한 뒤 OpenCV(cv2) 기반 이미지 분석(SSIM/ROI/HSV)으로
블랙 스크린 여부를 판정하는 방식을 도입했습니다.

## 대표 TC: 부팅 안정성 테스트 (폴더 삭제 후 재부팅)

### 검증 목적
IPTV는 채널리스트(SI) 또는 언바운드(unbound) 관련 폴더/데이터가 없으면
정상적으로 부팅되지 않는 특성이 있습니다. 이를 이용해 해당 폴더를 삭제한 뒤
재부팅했을 때 시스템이 정상적으로 복구·부팅되는지를 검증합니다.

### 테스트 절차
1. 루트 권한 확인
2. 대상 폴더 삭제 (예: `.../app/alticaptor/flash/si` — 채널리스트(SI))
3. 리부팅 명령 실행
4. 리부팅 체크 — PC-IPTV USB 연결을 `wait_for_device`로 대기(타임아웃 2분).
   2분 이내 연결 확인 시 부팅 정상 시작, 초과 시 부팅 시작 실패로 판정
5. 부팅 완료 체크 — 부팅 시작 시점에 검증 대상 APK들의 PID 값을 저장해두고,
   로그로 부팅 완료 시점을 확인한 뒤 해당 시점의 PID를 대조. 값이 같으면
   앱 리로딩 없이 정상 부팅, 다르면 해당 APK가 리로딩된 것으로 판단

### 결과
채널리스트(SI), 언바운드(위젯) 두 케이스 모두 삭제 후 재부팅 시
정상적으로 폴더가 재생성되며 부팅이 완료되는 것을 확인 (Allure 리포트 기준 Passed)

## 향후 계획

- Appium을 통한 element 기반 검증 확장 (현재 element ID 중복으로 특정이
  어려운 문제를 해결하는 방법을 모색 중)
- 빌드 서버(sFTP) 폴링을 통한 신규 빌드 자동 감지 및 테스트 트리거

## 기술 스택

Python, pytest, allure-pytest, OpenCV(cv2), PyYAML

## 실행 방법

```bash
# 테스트 실행 및 Allure 결과 생성
pytest tests/test_boot_stability.py -v --alluredir=reports/allure-results

# Allure 리포트 확인
allure serve reports/allure-results
```

## 실행 결과 (Allure Report)

![부팅 안정성 테스트 결과](./allure_boot_test_result.png)

채널리스트(SI), 언바운드(위젯) 폴더 삭제 후 재부팅 테스트 모두 Passed —
루트 권한 확인, 폴더 삭제, 리부팅 명령, 리부팅 체크, 부팅 완료 체크(6 sub-steps)
전 과정이 로그와 함께 기록됩니다.

