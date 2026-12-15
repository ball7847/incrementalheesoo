# TPT 1.3.1 원본 자동화 경계 확인 (2026-12-15)

근거: Jacorb90/Prestige-Tree pinned commit `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`. deployment-evidence.json의 `js/game.js` SHA-256 `5e445fdfa6c711fd477799d32bd792fe051005b7b66573e2b22949103eddc2f3`와 `js/layers.js` SHA-256 `4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04` (둘 다 VERIFIED).

- `js/game.js` 359~374: update(diff)의 생산 이후 메인 루프는 높은 row부터 하향 순회하고, 각 unlocked 레이어에서 `tmp[layer].autoPrestige && tmp[layer].canReset`이면 `doReset(layer)` 뒤 `layers[layer].automate()`를 호출한다. OTHER_LAYERS도 별도 순회. 고정 주기 ms 타이머가 아님.
- `js/layers.js` 369~371: Booster 자동 Prestige는 `hasMilestone('t',3) && player.b.auto && player.ma.current != 'b'`; 626~628: Generator는 `hasMilestone('s',3)` 및 toggle; 1006, 1009: Time Capsule은 `q` milestone 3과 toggle, Extra Time Capsule buyMax는 `q` milestone 1, autoExt 및 challenge 조건; 1712~1714 Space auto Prestige와 auto building에 별도 `q` milestone 3/7.
- TPT의 자동화는 '없음/미검토'가 아니라 milestone·player toggle·layer-specific action과 row update 순서를 가지는 원본 시스템이다. 각 toggle의 실제 시각, 원본 플레이 시각, reset 보존 범위, 전체 UI 경로는 별도 검증이 필요하다.

따라서 범용 엔진의 `activation_interval`이나 `tick_phase`와 동일 취급하지 않고 각 레이어의 `autoPrestige` 조건과 발생 후 reset을 대표 구간 native 테스트로 따로 검증한다. 자동화 source/catalog 은 정밀 game-wide parity를 인증하지 않는다.
