# 원본 자동화 시계·해금 규칙 비교 — 제한적 원본 근거

3개 게임의 기존 동결 자료만 사용한다. 새 원본 수치/시간은 생성하지 않는다.

- **Shark Incremental**: SHA 고정 source VM *초기 상태* 자동화 간격 및 기본 해금 상태 23행, 원본 30fps 기준. 일반 플레이에서 최초 해금/구매/실행한 시각은 확인되지 않았다.
- **Calculator Evolution**: Quantum dispatch의 소스 tick/phase 7행. `nominal_loop_seconds:null`이므로 1 tick을 현실 초로 변환할 수 없다. 해당 업그레이드의 실제 최초 구매·자동화 최초 실행 시각은 확인되지 않았다.
- **DodecaDragons**: 콜백 간격 nominal 500ms, 실제 경과는 Date.now 벽시계, 3개 자동화 조건/호출 순서. `script.js` 배포판 SHA 상태 **CONFLICT**를 보존하므로 공식 운영판 일치라고 인증하지 않는다.
- **TPT·IMR·AD**: 이 좁은 비교 카탈로그의 증거 묶음이 없다. 원본 게임에 자동화가 없다는 뜻은 아니다.

검증: `python growth-models/source_automation_clock_contracts.py`, `python -m unittest discover -s tests -p 'test_source_automation_clock_contracts.py' -v`. 로컬 UI에서는 `python -m balance.structural_web_app --port 8766` 후 '원본 자동화 시계 비교'를 선택. 출처 교체용 입력은 허용하지 않는다.

이 카탈로그는 source declaration/isolated runtime evidence만 기록하며 **원본 전체 게임 동등성 0**, 자동 밸런스 엄격 적격 0이라는 기존 평가를 바꾸지 않는다. 다음 단계는 실제 출발 상태에서 *첫 자동화 해금→구매→활성화→실행*, 리셋 전후 보존을 원본에서 직접 관측한 증거 구간이다.
