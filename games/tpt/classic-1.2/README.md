# The Prestige Tree Classic 1.2

Jacorb의 Classic은 The Mechanical Update(1.2)로 표기한다. [공식 실행 페이지](https://jacorb90.me/Prestige-Tree-Classic/)와 [고정 원본](https://github.com/Jacorb90/Prestige-Tree-Classic/tree/4dd41d6d6dca1a5acf51cde45134eed977ec29ac)을 비교했다. 직접 참조한 같은 사이트 JavaScript 16개가 일치했다. HTML은 Discord URL 스킴 변경과 사이트 분석 태그 추가로 달랐다. MIT는 고정 저장소 라이선스다. [SHA-256 근거](../../../sources/prestige-tree-classic.json)

Classic은 공통 `LAYER_DATA`와 일반·정적 계층용 중앙 리셋 및 역산 함수를 사용한다. Rewritten은 계층 객체와 엔진 모듈 경계로 나뉜다. 이 차이는 계산 방식이 공통인 경우에도 분기와 효과를 어디에서 수집할지 결정하는 사례다. Classic에서는 계층 22개와 리셋·역산 함수 2개를 별도 버전으로 기록했다. 초기 Prestige에서 입력점 250은 보상 5와 다음 보상 조건 360, 입력점 9는 보상 0과 첫 요구 조건 10임을 원본 Decimal VM에서 확인했다. 정적 계층과 후반 캡의 대조는 미완료다.

```sh
mkdir -p ../work
for script in break_eternity layers game; do
  curl -fsSL "https://jacorb90.me/Prestige-Tree-Classic/js/$script.js" -o "../work/tpt-classic-deployed-js_$script.js"
done
node games/tpt/classic-1.2/audit.cjs
python database/query.py records --game tpt --version classic-1.2 --kind prestige
```
