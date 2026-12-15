# DD Magic 초기화 및 성취 보존 경계

원본 배포 SHA 검증된 scripts/magic.js 및 constants.js, break_eternity.js를 사용한다. 전체 DD 배포와 저장소 비교는 일부 CONFLICT 상태이므로 전역 일치로 승격하지 않는다.

magicReset(triggerLayer)는 gold/fire/platinum 및 관련 생산기 레벨을 초기화하며 miner 비용 20으로 복원한다. achievement[0]>8이면 miner 1개로 시작한다. platinum upgrade 보존은 triggerLayer별 achievement[3]>=5 (magic), [7]>=3 (sigil), [20]>=2 (holyPolyhedron)에서 발생한다. 보존 조건 미충족 시에도 index 2,6은 그대로 남는다. magicToGet은 magic 잔액에 더해지고 상한이 적용된다. minerAutoBuyMax는 이 직접 콜백에서 수정되지 않는다. 상위 호출자의 후속 초기화는 별도 검증 대상이다.

3개 trigger × 경계 직전/정확한 값 × miner achievement 8/9 = 12개 원본 직접 실행 프로브. 정상 도달 시각·전체 상위 reset·오프라인 미검증.

실행: node --expose-internals games/dd/magic-reset-retention-probe.cjs (기존 pinned cache 필요).
