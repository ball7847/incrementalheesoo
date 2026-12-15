"use strict";
const byId = id => document.getElementById(id);
let latest = null;
let lastInput = null;
function mark(message, error = false) {
  const element = byId("message");
  element.textContent = message;
  element.className = error ? "bad" : "ok";
}
function input(value, label) {
  const element = document.createElement("input");
  element.value = String(value ?? "");
  element.setAttribute("aria-label", label);
  return element;
}
function appendEditorRow(targetId, values, labels) {
  const tr = document.createElement("tr");
  values.forEach((value, index) => {
    const td = document.createElement("td");
    td.appendChild(input(value, labels[index]));
    tr.appendChild(td);
  });
  const td = document.createElement("td");
  const remove = document.createElement("button");
  remove.type = "button";
  remove.textContent = "×";
  remove.setAttribute("aria-label", "행 제거");
  remove.addEventListener("click", () => tr.remove());
  td.appendChild(remove);
  tr.appendChild(td);
  byId(targetId).appendChild(tr);
}
function readRows(id) {
  return [...byId(id).querySelectorAll("tr")].map(tr =>
    [...tr.querySelectorAll("input")].map(x => x.value.trim()));
}
function asNumberText(value) {
  if (value === null || value === undefined) return "미도달";
  const n = Number(value);
  return Number.isFinite(n) ? n.toLocaleString("ko-KR", {maximumFractionDigits: 4}) : String(value);
}
function download(name, obj) {
  const blob = new Blob([JSON.stringify(obj, null, 2) + "\n"], {type: "application/json"});
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url; anchor.download = name;
  document.body.appendChild(anchor); anchor.click(); anchor.remove();
  URL.revokeObjectURL(url);
}
async function loadExample() {
  byId("example").disabled = true;
  try {
    const response = await fetch("/api/example", {cache: "no-store"});
    if (!response.ok) throw new Error("예제를 가져올 수 없습니다.");
    const data = await response.json();
    byId("goals").replaceChildren();
    byId("axes").replaceChildren();
    Object.entries(data.specification.goals).forEach(([key, goal]) =>
      appendEditorRow("goals", [key, goal], ["이벤트 ID", "목표 게임초"]));
    Object.entries(data.specification.variations).forEach(([key, axis]) =>
      appendEditorRow("axes", [key, ...axis], ["JSON Pointer", "최소", "최대", "개수"]));
    byId("economy").value = JSON.stringify(data.economy, null, 2);
    byId("policies").value = JSON.stringify(data.specification.policies, null, 2);
    byId("tolerance").value = String(data.specification.relative_tolerance);
    byId("cycle-count").value = String(data.specification.cycle_audit.count);
    byId("prestige-id").value = data.specification.cycle_audit.prestige;
    byId("currency-id").value = data.specification.cycle_audit.currency;
    latest = null;
    lastInput = null;
    byId("results").hidden = true; byId("empty").hidden = false;
    byId("download-report").disabled = true; byId("download-config").disabled = true;
    mark("합성 5회 환생 예제를 불러왔습니다.");
  } catch (error) {
    mark(error.message, true);
  } finally {
    byId("example").disabled = false;
  }
}
function readInput() {
  const goals = {};
  const variations = {};
  readRows("goals").forEach(([id, seconds]) => {
    if (!id || !seconds || Object.hasOwn(goals, id)) throw Error("목표 이벤트 ID가 비어 있거나 중복됐습니다.");
    goals[id] = seconds;
  });
  readRows("axes").forEach(([pointer, low, high, count]) => {
    if (!pointer || !low || !high || !/^\d+$/.test(count) || Object.hasOwn(variations, pointer))
      throw Error("탐색 변수의 경로·범위·정수 개수를 확인하세요.");
    variations[pointer] = [low, high, Number(count)];
  });
  return {
    economy: JSON.parse(byId("economy").value),
    specification: {
      goals,
      variations,
      policies: JSON.parse(byId("policies").value),
      relative_tolerance: byId("tolerance").value.trim(),
      cycle_audit: {
        prestige: byId("prestige-id").value.trim(),
        currency: byId("currency-id").value.trim(),
        count: Number(byId("cycle-count").value),
      },
    },
    verify_half_step: byId("half").checked,
  };
}
function addCell(tr, value) {
  const td = document.createElement("td");
  td.textContent = value;
  tr.appendChild(td);
}
function tableRows(id, rows) {
  const tbody = byId(id);
  tbody.replaceChildren();
  for (const values of rows) {
    const tr = document.createElement("tr");
    values.forEach(value => addCell(tr, value));
    tbody.appendChild(tr);
  }
}
function render(report) {
  const search = report.candidate_search;
  byId("empty").hidden = true;
  byId("results").hidden = false;
  byId("candidate-count").textContent = String(search.candidate_count);
  byId("qualified-count").textContent = String(search.qualified_candidate_count);
  byId("policy-count").textContent = String(search.policy_names.length);
  const qualified = report.status === "qualified_candidate_audited";
  byId("status").textContent = qualified
    ? "조건 충족 후보를 찾아 연속 환생까지 분석했습니다. 이는 지정한 목표·정책 범위에서만 유효합니다."
    : "조건 충족 후보 없음. 미도달 목표와 시간오차를 확인하세요. 환생 분석 및 경제 설정 내보내기를 수행하지 않았습니다.";
  const candidateRows = search.candidates.slice(0, 10).map((candidate, i) => [
    String(i + 1),
    Object.entries(candidate.values).map(([key, v]) => key.split("/").slice(-2).join("/") + "=" + v).join(", "),
    candidate.all_policies_within_target_windows &&
      (!search.half_step_verified || candidate.all_half_step_policies_within_target_windows) ? "통과" : "미달",
    candidate.worst_policy_goal_relative_absolute_error == null
      ? "미도달 목표 있음" : (Number(candidate.worst_policy_goal_relative_absolute_error) * 100).toFixed(2) + "%",
  ]);
  tableRows("candidates", candidateRows);
  const selected = search.best_qualified_sample || search.best_sample;
  const observations = [];
  for (const [policy, row] of Object.entries(selected.policy_results)) {
    for (const [goal, at] of Object.entries(row.times)) {
      const delta = row.relative_absolute_errors[goal];
      observations.push([policy, goal, asNumberText(at), delta == null ? "미도달" : (Number(delta) * 100).toFixed(2) + "%"]);
    }
  }
  tableRows("goal-results", observations);
  const chart = byId("chart");
  chart.replaceChildren();
  const cycleRows = [];
  const warnings = [];
  if (report.cycle_audit) {
    const policies = report.cycle_audit.policies;
    const max = Math.max(1, ...policies.flatMap(p => p.resets.map(x => Number(x.since_previous_reset_game_seconds))));
    policies.forEach(policy => {
      const heading = document.createElement("h4");
      heading.textContent = policy.name + " · " + policy.observed_reset_count +
        "/" + policy.requested_reset_count + "회 관측";
      chart.appendChild(heading);
      for (const item of policy.resets) {
        const row = document.createElement("div"); row.className = "bar-row";
        const label = document.createElement("span"); label.textContent = item.occurrence + "회 구간";
        const track = document.createElement("div"); track.className = "track";
        const bar = document.createElement("div"); bar.className = "bar";
        bar.style.width = Math.max(0, Math.min(100, Number(item.since_previous_reset_game_seconds) / max * 100)) + "%";
        track.appendChild(bar);
        const time = document.createElement("span"); time.textContent = asNumberText(item.since_previous_reset_game_seconds) + "초";
        row.append(label, track, time);
        chart.appendChild(row);
        cycleRows.push([policy.name, item.occurrence + "회", asNumberText(item.reset_time_game_seconds),
          asNumberText(item.since_previous_reset_game_seconds),
          asNumberText(item.currency_rate_post_actions_per_second)]);
      }
      if (policy.censored_from_occurrence !== null)
        warnings.push(policy.name + ": " + policy.censored_from_occurrence + "회부터 관측 종료까지 미도달");
      policy.cycle_flags.forEach(flag =>
        warnings.push(policy.name + ": " + flag.cycle + "회 " +
          (flag.kind.startsWith("accelerated") ? "가속" : "감속") +
          " (" + Number(flag.ratio).toFixed(3) + "배)"));
    });
  }
  tableRows("cycles", cycleRows);
  byId("diagnostics").textContent = report.cycle_audit
    ? (warnings.length ? warnings.join(" · ") : "설정한 임계값 기준 경고 없음. 게임 품질이 검증됐다는 뜻은 아닙니다.")
    : "적격 후보가 없어 환생 주기 분석을 실행하지 않았습니다.";
}
async function run() {
  byId("run").disabled = true;
  mark("로컬 경제 엔진에서 분석 중입니다.");
  try {
    const payload = readInput();
    const response = await fetch("/api/design", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "분석 요청이 실패했습니다.");
    latest = data;
    lastInput = payload;
    render(data.report);
    byId("download-report").disabled = false;
    byId("download-config").disabled = data.qualified_economy === null;
    mark(data.report.status === "qualified_candidate_audited"
      ? "설계 분석 완료: 적격 경제 후보가 확인됐습니다."
      : "분석 완료: 적격 후보가 없습니다.");
  } catch (error) {
    latest = null;
    byId("download-report").disabled = true; byId("download-config").disabled = true;
    mark("오류: " + error.message, true);
  } finally {
    byId("run").disabled = false;
  }
}
byId("example").addEventListener("click", loadExample);
byId("add-goal").addEventListener("click", () => appendEditorRow("goals", ["", ""], ["이벤트 ID", "목표 게임초"]));
byId("add-axis").addEventListener("click", () => appendEditorRow("axes", ["", "", "", "2"], ["JSON Pointer", "최소", "최대", "개수"]));
byId("run").addEventListener("click", run);
byId("download-input").addEventListener("click", () => {
  try { download("growth-design-input.json", readInput()); mark("입력 JSON을 저장했습니다."); }
  catch (error) { mark("입력 오류: " + error.message, true); }
});
byId("download-report").addEventListener("click", () => {
  if (latest) download("growth-design-report.json", latest.report);
});
byId("download-config").addEventListener("click", () => {
  if (latest && latest.qualified_economy) download("qualified-economy.json", latest.qualified_economy);
});
loadExample();
