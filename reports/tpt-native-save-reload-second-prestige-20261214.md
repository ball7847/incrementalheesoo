# TPT 공식 원본 저장→새로고침→두 번째 Prestige 연속성 검증

## 재현 범위

[고정 공식 원본](https://github.com/jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d)을 Chromium에서 새로 시작한다. 실제 Vue UI에서 P 트리 선택→첫 Prestige→p11 Begin 강화 버튼을 클릭하고, 원본 50ms 루프를 5초 진행해 중간값을 기록한 뒤 게임 내부의 `save()`를 실행한다. 실제 브라우저 `localStorage`에 저장된 상태에서 `page.reload()`로 재로딩하고 원본 `load()`, `fixSave()`, `updateTemp()`에 맡겨 상태를 복원한다.

저장 직전 게임의 원본 `toggleOpt('offlineProd')`로 **오프라인 생산을 꺼 둔다.** 이는 저장·불러오기만 검증하기 위한 명시적 환경 조건이며, 오프라인 생산 자체는 검증하지 않는다. 게임 재화·레벨·강화는 주입하지 않았다.

해시 범위는 기존 [TPT 두 번째 Prestige E4/M3 인증](../growth-models/tpt-scoped-two-prestige-m3-evidence.json)과 동일하다. 14개 GitHub 커밋 소스·배포 소스 중 13개는 바이트 일치, `index.html` 하나만 불일치하므로 공개 배포 HTML의 정확한 복귀와 동일하다고 주장하지 않는다.

[원본 브라우저 재현 코드](../games/tpt/tpt-save-reload-browser.cjs) · [고정 관측 요약](../games/tpt/tpt-save-reload-two-prestige-summary.json) · [최초 검증 성공 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49183151050).

## 실제 관측

| 상태 | 실제 원본 상태 |
|---|---|
| 게임 시작 | Points=10, P=0 |
| 첫 Prestige UI | P=1, Points=0 |
| p11 UI 구매 | P=0, p11 보유 |
| **5.0초 저장 직전 Points** | **4.99999999999999** |
| 원본 `save()` 후 실제 새로고침 | 원본 `load()` 복원 성공 |
| **복원 직후 Points** | **4.99999999999999** |
| 복원된 P 및 p11 | P=0, p11 보유 유지 |
| 10.00초 누적 게임 시간 | Points=10.000000000000007, 아직 Prestige 불가 |
| **10.05초** | 두 번째 Prestige 실제 UI 리셋 성공 |
| 두 번째 리셋 후 | Points=0, P=1, p11 유지 |

**동일한 10.05초** 결과가 이전 저장 없는 [원본 UI 경로](../games/tpt/tpt-native-ui-two-prestige-summary.json)와 일치한다. 재화의 소수 표현은 원본 Decimal 엔진의 실제 문자열 그대로 보존하며 임의 반올림하지 않았다.

## 설계·모델 적용 제한

- 단일 확인 경로에서 `save()`→실제 localStorage→브라우저 reload→원본 load/fixSave→이후 생산·구매 조건→두 번째 Prestige UI 리셋의 상태 연속성을 확인했다. 저장 전후 필드는 완전 일치한다.
- 이 결과는 다른 임의 저장 시점, 저장 파일 변조/이전 버전 마이그레이션, 오프라인 보상, 다른 계층, 실제 사람 플레이 시간의 검증이 아니다.
- 이 후속은 **이미 인증된 TPT E4/M3 첫 두 Prestige 구간에 저장·복귀라는 별도의 검증 조건을 추가**하는 것으로, 새로운 M3 구간으로 중복 집계하지 않는다.
- 원본 저장 경로에서 오프라인 설정을 명시적으로 끄므로 오프라인 경과시간·생산률을 새 게임 설계 밸런싱 값으로 차용하지 않는다.

자동 밸런싱 적격은 계속 false. 고정 원본 JSON 회귀 검사와 전체 CI 성공 시에만 main 병합을 인정한다.
