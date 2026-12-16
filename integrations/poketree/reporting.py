"""Policy/cohort diagnostic summaries; no unobserved milestone time imputation."""
from collections import defaultdict
from statistics import median
from .model import Model


def audit_dependencies(model=None):
    """Verify each level-20 energy gate has an available GP-only unlock source.

    This is a *structural* audit, not a proof of eventual random capture.
    """
    m=model or Model()
    gate=m.config["energy_gate"]
    findings={}
    for upgrade,energy_type in gate["types"].items():
        producers=[s for s in m.species if energy_type in s["types"]]
        valid=[]
        for s in producers:
            q=s["requires"]
            reason=[]
            for field in ("tree","leaves","root"):
                if q.get(field,0)>=gate["first_target_level"]:
                    reason.append(f"{field} >= level20")
            if "pokemon" in q or "pokemonAny" in q:
                reason.append("depends on other Pokemon (not direct)")
            if "region" in q:
                reason.append("requires unsupported region")
            if not reason:
                valid.append(s["id"])
        findings[upgrade]={"energy_type":energy_type,"sources":[s["id"] for s in producers],
                           "independent_pre_gate_sources":valid,
                           "structurally_open":bool(valid),
                           "note":"GP-only prerequisite reachable; actual capture is random and may be delayed"}
    return {"checks":findings,"all_open":all(v["structurally_open"] for v in findings.values()),
            "scope":"structural prerequisite check only; no guaranteed acquisition time"}


def cohort_report(portfolio,model=None):
    m=model or Model()
    cases=portfolio["cases"]
    groups=defaultdict(list)
    for r in cases:groups[r["policy"]].append(r)
    policies={}
    for policy,rs in groups.items():
        pokemon={}
        for spec in m.species:
            sid=spec["id"]
            acquired=[r["first_capture"][sid] for r in rs if sid in r["first_capture"]]
            pokemon[sid]={"observed":len(acquired),"trials":len(rs),
                          "capture_fraction":len(acquired)/len(rs),
                          "conditional_median_game_seconds":median(acquired) if acquired else None,
                          "min_observed_game_seconds":min(acquired) if acquired else None,
                          "max_observed_game_seconds":max(acquired) if acquired else None,
                          "right_censored_trials":len(rs)-len(acquired)}
        gate={}
        for upgrade in ("tree","leaves","root"):
            occurred=[r["first_gate_purchase"][upgrade] for r in rs if upgrade in r["first_gate_purchase"]]
            gate[upgrade]={"observed":len(occurred),"trials":len(rs),
                           "conditional_median_game_seconds":median(occurred) if occurred else None,
                           "right_censored_trials":len(rs)-len(occurred)}
        policies[policy]={"capture":pokemon,"level20":gate,
                          "population_range":[min(r["population"] for r in rs),max(r["population"] for r in rs)]}
    return {"source":m.config["source"],"dependency_audit":audit_dependencies(m),
            "policies":policies,"warnings":[
                "Conditional medians exclude runs where milestone was not observed; not population median",
                "Small cohorts are demonstration only; do not claim statistical reliability",
                "A milestone not observed within horizon is right-censored, not impossible",
                "No offline/game pause or optimal-player behavior modeled",
                "Level20 energy numeric prices are experimental, not approved"]}


def markdown_report(report):
    lines=["# PokeTree 연구용 경제 진단","",
        f"원본 게임 SHA: \`{report['source']['commit']}\`","",
        "## 20레벨 강화의 정적 재화 공급 검증",""]
    for u,v in report["dependency_audit"]["checks"].items():
        lines.append(f"- **{u}** / {v['energy_type']}: 선행 단계에서 직접 해금 가능한 생산종 = {', '.join(v['independent_pre_gate_sources']) or '없음'}")
    lines+=["","## 정책별 첫 획득 분포 (관측된 시뮬레이션만)","",
            "| 정책 | 포켓몬 | 획득 관측/시도 | 조건부 중앙값 (게임초) | 미획득·검열 |",
            "|---|---|---:|---:|---:|"]
    for policy,v in report["policies"].items():
        for sid,p in v["capture"].items():
            if p["observed"] or sid in {"rattata","bulbasaur","geodude","pikachu","eevee"}:
                t=p["conditional_median_game_seconds"]
                lines.append(f"| {policy} | {sid} | {p['observed']}/{p['trials']} | {t if t is not None else '미관측'} | {p['right_censored_trials']} |")
    lines+=["","## 주의사항",""]
    for w in report["warnings"]:lines.append(f"- {w}")
    return "\n".join(lines)+"\n"
