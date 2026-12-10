# Shark 리셋·구매 정책 정적 원본 감사 (2026-12-10)

고정 원본 커밋 `7c4003568bc62e070cb35e612674efce9ee2ef90`. [리셋 원본](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/resets.js), [업그레이드 원본](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/shark.js), [재화 원본](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/modules/currency.js).

아래는 함수 본문 직접 대조 결과이며 전체 런타임 실행 검증이 아니다. 직접 호출과 UI 진입 조건을 구분한다. 명시적 초기화만 기록하며 간접 호출의 추가 효과는 별도 검증한다.

| 리셋 | 진입 요구 | 직접 초기화 및 조건 | 하위 doReset 호출 |
|---|---|---|---|
| prestige | 누적 Fish >= 1e36 | Fish=1, 누적 Fish=0, Shark level=0, s1–s4=0 | 없음 |
| core | 누적 Prestige >= 1e450 | Prestige 보유·누적=0, p1–p3=0; c1 없으면 연구 p3/e1/e2=0; 탐험 0–3 재화·강화 초기화, c2 반올림 값 k 이상 깊이 초기화, best_bh>=4이면 탐험 base=1 아니면 0; active=-1 | prestige |
| humanoid | 현재 Fish >= humanoid.require | Core 재화·누적·reactor 0–7 초기화, radiation 비활성·amount/boost=0, goal6 있으면 gen=1; best_bh<4 및 goal1 없음이면 assembler 초기화; s5=0; goal4 없으면 지정 연구 9종 초기화; 탐험 0–4 깊이는 goal3 있으면 maxDepth 아니면 0; rank=0, particle accelerator 비활성 | core |
| black-hole | 입자 가속 percent 합 >=6 | best_bh<3이면 하위 리셋 횟수·자동화 레벨·humanoid shark·feature 초기화, 그 외 humanoid shark=10; best_bh<4이면 goal 제거, 그 외 0–8 부여; 광석 0–8, mining tier, forge queue/time, particle percent 초기화; milestone8 없으면 faith/tree/pre-BH 연구 초기화 및 h2 없으면 forge level 초기화; m1–m5=0; 하위 호출 후 remnants·upgs 0–15 초기화, best_bh>=4이면 깊이 5종 최대, Pluto 미관측 시 constellation 재화 초기화, REBIRTH.restore 호출 | humanoid |
| sacrifice | 현재 Fish >= dark-matter.require 및 bh>=8 | bh=research.dm1; milestone10 없으면 연구 s1/s2/s3 초기화 | black-hole |
| reserv | ss_difficulty>=2 및 observ>=require | observ=0, o1–o5=0 | 없음 |
| traject | ss_difficulty>=4 및 reserv>=require | reserv=0, r1–r5=0 | reserv |
| hadron | ss_difficulty=0 및 Fish>=hadron.require | reactor 0–11, singularity upgs 16–17, dm/total_dm/bh_tier, rocket parts/completion, pre-Hadron 연구, mining ascend/모든 광석, m6–m9, shark tier 및 galactic best Fish 초기화; starter6이면 dm1=8/r3=1/t3=1 | sacrifice |

## 지급 및 호출 의미
- prestige/core/humanoid/sacrifice 일반 reset은 보상 지급, 해당 횟수 증가, feature 진행 후 초기화. force=true이면 이 지급 부분 생략. core의 assembler strength 복사는 force와 무관하게 실행된다.
- reserv/traject 일반 reset은 해당 재화만 지급하며 force는 지급을 생략한다.
- black-hole 및 hadron은 컷신/일시정지 조건이 있어 별도 분기 검증이 필요하다. black-hole reset(true)는 일반 지급 및 doReset을 실행하지 않는다. hadron force는 pause가 없을 때 하위 초기화를 수행한다.
- gainCurrency는 보유량과 total 속성이 있는 경우 누적량도 증가시킨다. increaseFeature(v)는 현재 feature가 정확히 v-1일 때만 증가한다.
- doReset(id,force)는 force 또는 확인창 비활성 상태에서 require 만족 시 직접 실행하며, 그 외 require 만족 시 확인창 콜백을 호출한다. RESETS[id].reset 직접 호출은 이 외부 조건과 동일하지 않다.

## 구매·효과
| 업그레이드 | 초기 비용 | 일반 비용 (l=현재 레벨) | 진입 |
|---|---:|---|---|
| s1 | 100 Fish | 100*1.1^l | Shark>=3, non-Omni |
| s2 | 1e6 Fish | 1e6*10^(l^1.25) | Shark>=7, non-Omni |
| s3 | 1e21 Fish | 1e21*1000^(scaleAll(l,su_s3)^1.25), c3이면 reactor3 제곱근 계열 | Shark>=15, non-Omni |
| s4 | 1e135 Fish | 1e135*1e5^(scaleAll(l,su_s4)^1.25), c3이면 reactor3 root | Shark>=38, 연구 p3, non-Omni |
| p1 | 1 Shard | ceil(2^(l^1.1)) | Prestige 횟수>0, non-Omni |
| p2 | 1000 Shards | 1000*10^(l^(1.25-researchEffect(p9,0))) | Prestige 횟수>0, non-Omni |
| p3 | 1e33 Shards | 1e33*1e6^(l^2), c3이면 reactor3 root | 연구 p3, non-Omni |

일반/최대 구매는 잠금·노출·요구·현재 가격을 검사한다. 최대 구매는 최종 구매 레벨 가격만 차감하며 무차감 플래그가 있으면 차감하지 않는다. 무차감도 현재 비용의 충족은 필요하다. Fish는 연구 p2, Prestige는 Ice 탐험 milestone index 2 (깊이 1000 또는 singularity milestone3 경로)로 무차감 플래그가 설정된다. 효과 계산 전 s1–s4는 getCRBoost(2), p1–p3는 getCRBoost(6)을 레벨에 곱한다. p1 효과는 3^(유효 레벨 * simpleResearchEffect(p5))에 cap 또는 overflow를 적용한다. 실제 효과 및 경계는 별도 실행 필요.

## 다음 실행 검증
`node games/shark/reset-purchase-regression.cjs`는 원본 VM에서 Prestige 지급/강제 초기화, p1 bulk, Fish 무차감 조건을 독립 상태로 검사하도록 작성했다. CI 결과 전에는 통과를 주장하지 않는다. 정규화 총계와 readiness는 변경하지 않았다.
