# 실행 목록

## 2026-12-11 Shark 연속 성장 후속 과제

- [x] 기존 42초 원본 체크포인트를 보존한 120초 Shark 레벨/s1 정책 원본 실행과 샘플 고정
- [x] 첫 Lv.5, Fish/s, 구매 횟수 및 첫 Prestige 미도달을 13번째 성장 구간으로 표준화
- [ ] **Shark**: 첫 Prestige 전에 필요한 연구·추가 업그레이드의 원본 해금·구매 정책을 연결하여 실제 도달 가능한 다음 구간을 선정. 120초 정책의 Prestige 미도달을 전체 게임 불가능 판정으로 바꾸지 않는다.
- [ ] **Shark**: 240초 원본 VM 초과 비용을 피하도록 원본 실행 체크포인트와 검증된 상태 재개 구간을 연결하고, 저장/오프라인·조건부 자동화를 분리 대조.
- [ ] 첫 Prestige 실제 원본 재시작 전후의 보상·지속 효과·회복시간을 M2에서 M3 조건으로 차례로 검증.


## 전환 방식 우선 실행 백로그 (2026-12-11, 향후 작업 기준)

운영·검증 기준: [성장 모델 중심 마이닝 가이드](docs/growth-model-first-mining.md), [지표 계약](comparisons/metric-contracts.md).

- [x] 원본 증거 E0~E5 / 성장 모델 M0~M5 단계, 공통 지표, 구간별 완료 기준을 문서로 확정
- [ ] 6개 게임별 **동등 목표 이벤트 1개 이상**을 정의하고, 기존 실험의 start_state_provenance/E/M/빠진 함수/참조 대조 여부를 감사
- [ ] **DD** 30분·4시간 기존 모형을 구간 템플릿으로 이관하고, 정상 UI 해금과 원본 전체 적립/생산, Stage2 이후 Stage3 및 Fire 강화2/4/5의 반례 대조
- [ ] **TPT** 실제 `rowReset`+`doReset`+`layerDataReset` 연쇄·첫 프레스티지 후 회복 시간 검증; 기존 28개 메서드 개별 실행과 종단 검증을 분리
- [ ] **CE** 초기 프로세스/두 통화 비용→Quantum 전환의 원본 연속 상태·기준선·성장 시간 검증
- [ ] **Shark** 첫 Prestige→반복 Prestige→Core의 실제 생산·보상·재투자·자동화 시나리오 비교
- [ ] **IMR** 첫 Mass 리셋의 정상 도달 경로와 원본 Decimal/스케일링 구간 비교, 비유한 비용은 별도 관리
- [ ] **AD** 저티어 Dimension 생산 사슬→Galaxy/Infinity의 정상 구간 재현과 자동구매 전후 시간 검증
- [ ] 실제 정상 도달 가능한 게임 구간 1개를 최초 **M3**로 승격하는 경우 참조 원본 체크포인트와 오차·범위를 명시하고 CI 재현
- [ ] 적법하게 비교 가능한 동일 이벤트/지표의 게임 간 쌍을 구축하고, 원본 패턴과 새 게임 적용 가설을 분리
- [ ] 최초 새 게임 수치 밸런스 제안은 사용자 목표 시간·행동 빈도·보상 곡선에 대한 가설과 민감도 검증을 포함; 사용자 승인 전 확정 금지

> 위 체크는 **향후 실행할 작업**이며, 기존 2,551 정규화 및 47개 공식·2,606 TPT 격리 호출을 M3 또는 자동 밸런스 완료로 승격하지 않는다.

---


- [x] Calculator Evolution에서 배열·UI·수치 함수 연결 자동 추출 및 초기 경계·시뮬레이션
- [x] Prestige Tree Rewritten과 DodecaDragons의 인벤토리, 핵심 공식 표본, 초기 진행, 수치 차이 기록
- [x] Shark·IMR의 전체 첫 번째 스크립트 집합으로 레지스트리 조사, 대표 수치 함수와 초기 진행
- [x] AD 고정 원본의 선언형 후보, 주요 공식 검증과 초기 Dimension 실험
- [x] SQLite 통합 조회와 버전별 근거, 관계·커버리지 감사
- [x] 신규 밸런스 CLI, 민감도, 시간 역산, 초기 설계 가이드
- [ ] CE 개별 업적 보상과 조건, 모든 연구 비용 및 적용 순서, Quantum/Singularity 자동화와 Infinity 유지 정책을 독립 대조
- [ ] TPT의 모든 layer 콜백과 의존성을 정규화하고 단계별 리셋·오프라인 전이를 검증
- [ ] DD 중앙 스크립트의 전역 상태·초기화·UI 해금을 연결하고 공개 Save Bank의 단계 재현
- [ ] Shark·IMR의 제약 순서, 중첩 스케일링, 실제 구매·리셋, 후기 해금 후보에 대응하는 레코드 작성
- [ ] AD의 보존·저장 이전·자동화, 모든 상위 차원 및 후기 시스템 대조
- [ ] Classic 1.2의 정적 계층과 후반 캡 대조를 추가하고 Rewritten과 별도 버전으로 비교
- [ ] 확인된 모집단의 전수 집계를 기록하고 후기 진행·해금·민감도와 통합 결과를 재검증

- [x] Shark 초기 Core/Humanoid/BH 및 Solar 조건부 리셋 26개 격리 시나리오와 자동화 10개 구매·해금 테스트 작성
- [ ] Shark Black Hole 후기 조건에서 최종 보존 행렬을 확대하고 실제 연속 플레이 체크포인트를 확보

- [x] Shark Prestige/Core 누적 재화 문턱·p4·Shark20 상태의 58개 지급 함수 표본 작성 및 원본 대조
- [ ] Shark 첫 Prestige 이후 실제 경과 시간과 반복 보상 정책, Core 진입까지의 실제 플레이 궤적 연결

- [x] DD Gold 0~2000, Platinum 보정 3종에서 원본 Miner 개별·일괄 구매 6,003개 초기 상태 비교
- [ ] DD 광부 구매 정책 불일치의 실제 틱·클릭 정책별 성장 시간 및 다른 생산 시설 해금 영향 정량화

- [x] DD 실제 `buyMiner`/`buyMaxMiners`와 `produceGold`로 300초·9정책 시간축 비교 및 270개 체크포인트 고정
- [ ] DD 배포 UI 업데이트/생산 계산 주기를 재현하고 Fire·Dragon 해금, Platinum 조달 비용을 포함한 장기 정책 비교

- [x] DD 공식 배포 150ms 생산 갱신 / 500ms Gold 적립을 단일 고정 시계로 대조하고 기존 9개 성장 궤적과 범위 한정 동치 확인
- [ ] DD 타이머 지연·이벤트 순서 민감도, Fire 및 Dragon 단계의 실제 동작·정책 효과 검증

- [x] TPT Rewritten addLayer 31개에서 동적 콜백 2,116개와 조건·효과 헬퍼 호출 1,165개 정적 인덱스 생성
- [ ] TPT layerShown/doReset/effect/canAfford에 대해 실제 원본 실행 상태를 구성하고 최초 검증 가능 조건들을 점진적으로 확장

- [x] TPT 초기 계층 layerShown 15종 × 상태 7개를 공식 원본 함수로 직접 실행하고 105개 결과 고정
- [ ] TPT 실제 초기 정상 진행 및 고급 layerShown/canReset/doReset 결합 상태 검증

- [x] TPT 31개 계층의 layerShown을 17개 가상 해금 상태에서 527회 원본 실행, 초기 a·sc·ab 조건 확인
- [ ] TPT doReset 단계별 keep 행렬과 canReset 경계(가상 상태 vs 정상 진행)를 원본 실행으로 검증

- [x] TPT p/t/e/s/m 원본 doReset 1,040회 실행해 layerDataReset 호출과 보존 목록 확인
- [ ] TPT 다른 doReset 계층과 실제 layerDataReset 필드별 보존 검증, 후반/오프라인 전이 정합성 비교

- [x] TPT Space 계층 원본 layerDataReset까지 통합하여 q2 보존 조건별 최종 필드 8개 실험
- [ ] TPT 실제 전 buyables 등록 및 다른 계층 전체 rowReset 전파와 저장 마이그레이션 검증

- [x] DD Fire 강화 6개 native single/bulk × 16 초기 Fire 잔액, 총 96개 실험 및 Fire 500 정확 비용 경계 기록
- [ ] DD Fire 실제 생산·Dragon unlock과 강화 6종 구매의 장기 성장시간 연결 및 기하급수 역산 오차 확장

- [x] DD Dragon 업그레이드 10단계 및 Dragon/Fire 해금 37개 원본 구매·비차감 경계 검사
- [ ] DD 실제 UI 단계별 해금 흐름, Fire 생산 및 Dragon 레벨 시간 성장과 연결된 정상 플레이 시뮬레이터 확장

- [x] DD native Gold/Miner/Fire/Dragon 초기 해금 8정책 × 1800초를 결합한 480개 시각 체크포인트 검증
- [ ] DD 광부 구매 중단 저축 경로에서 실제 Adult Dragon 진입 및 Fire/Gold 생산 분기 원본 실행, 이후 다양한 Fire 강화 정책 비교

- [x] DD 광부 구매를 Fire 탭 해금 뒤 중지하는 저축 정책으로 4시간 내 Adult Dragon 원본 Stage2 및 ×100 Fire 생산 분기 도달
- [ ] DD 기존 전체 구매·성체 저축 정책의 교차 투자 및 Fire 강화2/4/5·Dragon Stage3 경로, 실제 UI·비동기 저장·오프라인 비교

- [x] TPT doReset 28개 전체 소스 AST의 보존 콜백/조건/직접 플레이어 상태 쓰기 지도 작성
- [x] TPT b/sb/sg/ss/hn/ma/mc/ne/id/c 10개 콜백 추가, 630개 원본 분기 상태 실행 및 id+4 포인트 경로 확인
- [x] TPT 나머지 13개 리셋 콜백 936회 원본 호출에서 직접 player 필드 변화 및 row 조건 확인
- [ ] TPT r/n/ge/h를 실제 layerDataReset과 연결해 최종 필드 값·전체 rowReset 종단 검증

- [x] 전환 후 기존 6게임의 성장 실험을 12개 M2 부분 구간/65 정책으로 분류(기존7+Shark42초1+TPT25초1+IMR90초1+DD Stage2 이후 4시간1+CE CPU/Base240초1)하여 provenance/종료 이벤트/미도달/생략된 시스템을 기록
- [x] 같은 목표·구간 내 비교 29쌍을 지표 계약에 따라 계산하고, 미도달 9쌍을 null로 보존, Python/Node 재현 테스트 연결
- [ ] 최소 1개 구간의 원본 정상 도달/체크포인트 독립 대조를 확보하여 **M3** 판정 가능성 검토
- [ ] 각 게임별 정책 변형뿐 아니라 전·후 리셋·자동화·실제 원본 구매 효과까지 이어지는 성장구간 구축

- [x] TPT 원본 `rowReset`와 8개 초기 계층의 원본 `doReset`, 실제 `layerDataReset`·초기화 원본을 통합해 24개 전후 저장필드 상태 검증
- [ ] TPT 원본 전체 `doReset` 입구·`canReset`·gain과 초기 point 생산·리셋 후 회복시간을 연속 실행해 M3 후보 진입

- [x] TPT p 최초 Prestige 원본 `getResetGain/canReset/doReset/sc.js` 11개 요구·보상 경계 검증(10→1, 40→2 등)
- [ ] TPT p11 업그레이드 원본 구매·초당 점수 생산·첫/둘째 정상 Prestige·원본 UI 대조를 연결하여 시간 모델 완성 검토

- [x] Shark 원본 VM 42초 3정책에서 s1 1회/반복 구매와 Fish 잔고 첫 역전/미도달, 생산량·지출 결과 검증
- [ ] Shark 첫 Prestige와 Core까지 원본 구매/수익/리셋/회복 시간을 연결해 42초 단기 유동성 결과의 정책 범위를 확대

- [x] TPT 원본 초기 Points10→첫 P1→p11 실제 비용/구매·1 Points/s 생산→두 번째 P를 25초×5정책으로 연결하고 제한/미도달 별도 기록
- [ ] TPT 첫 p11 성장 구간에 원본 브라우저 tick/updateTemp/업적·마일스톤과 독립 플레이 경로 대조를 추가해 M3 검토

- [x] IMR 원본 VM 90초 첫 Rank·Muscler 0/1/3회와 Rank 지연 등 5정책, 2개 정책의 Mass 잔액 역전 검증
- [ ] IMR Rank2 이후 정상 해금/리셋/스케일링, 첫 자동화·상위 보상 연결 및 원본 브라우저 대조

- [x] DD Stage2 기존 4시간 주입 상태에서 Fire2/4/5 실제 원본 구매와 생산 분기를 결합해 14개 후속 4시간 정책·1,680 체크포인트 및 단기/장기 Gold 목표 정책 역전을 검증
- [ ] DD Stage3 Gold1조 미도달의 누락된 원본 Alchemy 해금·Platinum 전환/효과, 전체 생산 루프·UI 해금과 150/500ms 시간 정책을 연결해 정상 플레이 기반 M3 가능성 평가

- [x] CE 초기 원본 33ms·240초 상태에서 CPU↔Base 선구매·우선 저축·단독·미구매 5정책과 복합 목표 시간 7.128초 차이 검증 및 공통 레지스트리 반영
- [ ] CE 원본 CPU/Base 이후 Reboot·Research Point·Quantum 해금과 정상 UI 입력·체크포인트를 연결해 유의미한 장기 목표 시간 완성

## Shark 첫 Prestige 해금/첫 구매 게이트 실행 감사

- [x] s1·s2·s3 해금 레벨과 비용 99/100/101%의 원본 구매 경계 18상태 고정
- [x] 누적 Fish 1e35·1e36·1e37·1e40의 Prestige 해금·지급 4상태 고정
- [ ] 신규 120초 성장 기준에서 **Lv.7 정상 연속 도달 및 s2 실구매**, 이후 Lv.15 s3, 누적 Fish1e36 첫 Prestige를 단계별 원본 궤적으로 연결

