# Shark/TPT 첫·두 번째 Prestige 원본 관측 목표시간 선택기 (2026-12-11)

새 [원본 관측 전용 선택기](../growth-models/native_prestige_time_selector.py)는 다음 자료에 대해서만 이미 실험된 정책 중 정해진 **게임 내부 시간 마감**을 충족한 후보를 조회한다.

- Shark: [첫 Prestige 원본 10Hz·4정책 JSON](../games/shark/prestige-native-sparse-samples.json). 첫 목표 도달 기준 전역 시작 초, 7200초 관측 상한. 상한600 3052.4초, 400 3839.3초, 300후 재투자5122.2초, 상한300은 7200초 이내 **미관측**.
- TPT: [첫 P→p11→두 번째 P 0.5초·5정책 JSON](../games/tpt/first-p11-two-prestige-samples.json). 초기 Points10, 다른 레이어 미해금 스텁, 기준 시작0초, 관측 상한25초. 즉시 p11 10초, p11 2초 지연12초, 5초 지연15초, p11 미구매 25초 이내 **미관측**.

| CLI 질의 | 관측 마감 충족 정책 |
|---|---|
| Shark 첫 Prestige 3600초 이내 | `fixed-600` |
| Shark 첫 Prestige 4000초 이내 | `fixed-600`, `fixed-400` |
| TPT 두 번째 P 10초 이내 | `first0_buy0` |
| TPT 두 번째 P 12초 이내 | `first0_buy0`, `first0_buy2` |

실행:
```sh
python growth-models/native_prestige_time_selector.py --segment shark-first-prestige --deadline 3600
python growth-models/native_prestige_time_selector.py --segment tpt-second-prestige --deadline 12
python -m unittest discover -s tests -p test_native_prestige_time_selector.py -v
```

## 보수적 제한

- 기준은 **해당 게임/버전/가상 행동 정책의 원본 부분 VM 실험**, 모두 M2다. 브라우저 또는 인간 플레이 평균·최적 정책이 아니다.
- 다른 게임이나 다른 초기 상태의 절대시간을 한 번에 순위화하지 않는다. Shark 320초 이전 공통 행동 일정과 TPT 시작 Points10 조건은 각각 고정돼 있다.
- 미관측/null은 실패·불가능·무한 시간으로 바꾸지 않는다. 외삽·새 비용 역산·수치 생성·행동 횟수 추론을 수행하지 않는다.
- 사용자가 새 게임의 목표시간을 제안할 때 이 도구는 **예시 정책 중 관측된 마감 충족 여부만** 보여주며 신규 게임의 수치를 자동 확정하지 않는다.
- `M3` 또는 `normal_play_verified=true`, `automatic_balance_ready=true`처럼 다른 신뢰도 상태가 입력되면 거부한다. 기존 14구간·72정책과 독립인 파생 조회이며 중복 집계하지 않는다.
