# Shark 원본 23개 자동화 unlock 조건: 직접 함수 실행 (P1)

원본 배포 고정 커밋 7c4003568bc62e070cb35e612674efce9ee2ef90의 js/features/automation.js를 SHA-256 검증 후 Node VM에 로드하여, 자동화 23개 전체의 원본 unl() 술어를 직접 호출한다.

재현: node games/shark/automation-unlock-vectors.cjs (작업 디렉터리에 ../work의 SHA 고정 원본 소스 필요, python tools/fetch_evidence.py shark). 기본 Four-game pinned runtime GitHub Actions의 Shark 원본 검사에도 포함한다.

- 원본 첫 상태: 23개 자동화 모두 잠김(원본 첫 상태 기록만 의미).
- feature 2 주입: shark와 su가 해금되고 spu는 Ice 깊이 조건 등이 없으면 잠긴 상태.
- feature 2 및 Ice depth100 주입: spu 조건 true.
- core.times=1: eu 조건 true.
- humanoid.times=1: core_reactor, core_radiation 조건 true.
- feature25: nucleobase 조건 true.
- Singularity best_bh2와 best_bh5 주입에서 일부 자동화 조건 true.
- Omni 활성+tier9/19/22/30에서 서로 다른 Omni 자동화 조건 true. 일반 Shark 자동화는 Omni 활성 중 잠길 수 있다.

14개의 독립 주입 상태 × 자동화 23개 = 원본 unl() **322회 호출**. 실제 실행 중 UI/구매·성능 효과/각 상태의 도달 가능성·정상 유저 행동 경로를 검증한 것은 아니다.

CI는 원본 파일 해시, AST에 가까운 소스 선언 23개 ID/줄 위치와 VM 자동화 등록 23개 대응, 이미 저장된 source interval catalog와 일치하는지 검사한다. 특정 경계 상태에서 원본이 직접 반환한 참거짓을 테스트한다. 출력에 source 행·원본 출처 해시와 각 주입 상태에서 true인 자동화 ID를 공개한다.

**주의:** unlocked == 구매 가능 시각 아님. 최초 사용가능 시각, 실제 구매·토글·발동 시각은 모두 미관측이며 별도 원본 정상 진행/시계 정책 대조가 필요하다. Shark 28일 개인 현실 기록을 게임초로 역산하지 않는다. 원본 6게임 전체 인증/엄격 자동 밸런스 적격도 0으로 유지한다.
