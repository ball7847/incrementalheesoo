# Prestige Tree Rewritten 레이어 연결

화살표는 `layers.js`의 정적 `branches` 선언을 선행 방향으로 옮긴 것이다. 시각적 연결과 실제 해금 조건은 별도로 해석해야 한다. 괄호 숫자는 선언의 행 값이다. [정의](https://jacorb90.me/Prestige-Tree/js/layers.js)

```mermaid
flowchart LR
  layer_p["prestige (0)"]
  layer_b["boosters (1)"]
  layer_g["generators (1)"]
  layer_t["time (2)"]
  layer_e["enhance (2)"]
  layer_s["space (2)"]
  layer_sb["super boosters (2)"]
  layer_sg["super generators (2)"]
  layer_h["hindrance (3)"]
  layer_q["quirks (3)"]
  layer_o["solarity (3)"]
  layer_ss["subspace (3)"]
  layer_m["magic (4)"]
  layer_ba["balance (4)"]
  layer_ps["phantom souls (4)"]
  layer_hn["honour (5)"]
  layer_n["nebula (5)"]
  layer_hs["hyperspace (5)"]
  layer_i["imperium (5)"]
  layer_ma["mastery (6)"]
  layer_ge["gears (6)"]
  layer_mc["machines (6)"]
  layer_en["energy (4)"]
  layer_ne["neurons (4)"]
  layer_id["ideas (5)"]
  layer_r["robots (5)"]
  layer_ai["AI (6)"]
  layer_c["civilizations (6)"]
  layer_p --> layer_b
  layer_p --> layer_g
  layer_b --> layer_t
  layer_b --> layer_e
  layer_g --> layer_e
  layer_g --> layer_s
  layer_b --> layer_sb
  layer_g --> layer_sg
  layer_t --> layer_h
  layer_e --> layer_q
  layer_sb --> layer_o
  layer_t --> layer_o
  layer_s --> layer_ss
  layer_o --> layer_m
  layer_h --> layer_m
  layer_q --> layer_m
  layer_q --> layer_ba
  layer_ss --> layer_ba
  layer_q --> layer_ps
  layer_h --> layer_ps
  layer_m --> layer_hn
  layer_ba --> layer_hn
  layer_o --> layer_n
  layer_ps --> layer_n
  layer_ss --> layer_hs
  layer_ba --> layer_hs
  layer_ss --> layer_i
  layer_hn --> layer_ma
  layer_hs --> layer_ma
  layer_ps --> layer_ma
  layer_n --> layer_ge
  layer_r --> layer_ge
  layer_hs --> layer_mc
  layer_i --> layer_mc
  layer_id --> layer_mc
  layer_sb --> layer_en
  layer_o --> layer_en
  layer_ss --> layer_ne
  layer_sg --> layer_ne
  layer_ne --> layer_id
  layer_en --> layer_r
  layer_r --> layer_ai
  layer_id --> layer_ai
  layer_i --> layer_c
  layer_id --> layer_c
```
