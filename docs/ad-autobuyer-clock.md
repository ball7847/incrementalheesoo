# AD 자동화 시간·강화·보존

고정 source 0b70035ab849f3d79c3a873e94171c62b3d08cf5. inventory의 3개 파일 SHA-256을 검사하고 원본 클래스 선언만 실행한다. 시간은 records.realTimePlayed의 ms이며 게임 생산시간과 구분한다. Dimension Boost NC10, Galaxy NC11 완료로 해금되며 Pelle 제한, 전역/개별 토글, 구매 가능 및 요구량 조건이 적용된다. 강화는 비용 두 배, 기본 간격 0.6배 및 100ms 하한; Break Infinity 속도 효과로 실제 50ms 가능. Eternity 보존 여부에 따라 강화 상태가 유지 또는 초기화된다. 일반 Boost는 Galaxy에서 시계 초기화, Buy Max 해금 후 Infinity로 변경; Galaxy 시계는 Infinity에서 초기화. 외부 상태와 구매 콜백은 스텁이므로 정상 플레이 및 전체 경제 효과 미검증.

실행: NODE_PATH=../work/ad-deps/node_modules node games/ad/autobuyer-clock-probe.cjs ../work/ad-pin
