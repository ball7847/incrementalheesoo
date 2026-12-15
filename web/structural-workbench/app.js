"use strict";
const el=id=>document.getElementById(id);let latest=null;
function status(t){el("status").textContent=t;}
function table(headers,rows){const t=document.createElement("table"),h=document.createElement("tr");headers.forEach(v=>{const th=document.createElement("th");th.textContent=v;h.appendChild(th)});t.appendChild(h);rows.forEach(values=>{const tr=document.createElement("tr");values.forEach(v=>{const td=document.createElement("td");td.textContent=v==null?"미관측":String(v);tr.appendChild(td)});t.appendChild(tr)});return t;}
function download(name,value){const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)+"\n"],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download=name;a.click();URL.revokeObjectURL(url);}
async function load(){el("load").disabled=true;try{const r=await fetch("/example/"+el("mode").value,{cache:"no-store"}),j=await r.json();if(!r.ok)throw Error(j.error||"예제 없음");el("source").value=JSON.stringify(j.specification,null,2);latest=null;el("table").replaceChildren();el("result").textContent="";el("summary").textContent="";el("timeline").replaceChildren();el("save-result").disabled=true;status("합성 예제 로드 완료");}catch(e){status("오류: "+e.message)}finally{el("load").disabled=false}}
function render(mode,data){let head,rows,desc;const result=data;
if(["portfolio","grid","automation_concepts","layer_concepts","prestige_curves"].includes(mode)){const p=mode==="portfolio"?result:result.portfolio_result;desc="추천 "+(p.recommended_id??"없음")+" · 적격 "+p.candidate_results.filter(x=>x.qualified).length+"/"+p.candidate_results.length;head=["후보","유형","적격","목표시간 오차","최악 재화"];rows=p.candidate_results.map(x=>[x.id,x.class,x.qualified?"예":"아니오",x.total_absolute_timing_error,x.worst_policy_terminal_balance]);}
else if(mode==="export_package"){desc="패키지 상태 "+result.status+" · 선정 "+(result.selected_id??"없음")+" · 승인되지 않은 합성 설계안";head=["정책","목표","관측시각","허용오차","통과"];rows=result.package?result.package.goal_observations.map(x=>[x.policy_id,x.type+"/"+x.id,x.observed,x.tolerance,x.qualified?"예":"아니오"]):[];}
else if(mode==="scenario"){desc="관측 이벤트 "+result.event_count+"건 · 생략 고정 틱 "+result.fixed_ticks_avoided;head=["게임초","이벤트","대상"];rows=result.event_timeline.slice(0,100).map(x=>[x.time,x.type,x.id]);}
else if(mode==="parity"){desc="대표 구간 전부 일치 "+(result.all_prefixes_match?"예":"아니오")+" · 전체 기간 검증 "+(result.full_horizon_checked?"예":"아니오");head=["게임초","동일","고정 평가","가속 평가"];rows=result.prefixes.map(x=>[x.prefix_game_seconds,x.match?"예":"아니오",x.fixed_evaluations,x.hybrid_evaluations]);}
else if(mode==="progression"){desc="게임초 "+result.duration_game_seconds+" · 레이어 "+result.layers.length+"개 · 마일스톤 "+result.milestones.length+"개";head=["유형","ID","첫 관측 게임초","상태"];rows=[...result.layers.map(x=>["레이어",x.id,x.first_time,x.status]),...result.milestones.map(x=>["마일스톤",x.id,x.first_time,x.status]),...result.automations.map(x=>["자동화",x.id,x.first_event_times.automatic_action,x.non_execution_status]),...result.resets.map(x=>["환생",x.id,x.start_to_first_seconds,x.observed_count+"회 관측"])];}
else if(mode==="dependencies"){desc="노드 "+result.nodes.length+"개 · 선행조건 순환 "+result.cycles.length+"개 · 잠재 교착 "+result.potential_prerequisite_deadlock_nodes.length+"개";head=["구조 노드","선행조건","하위 의존","잠재 교착"];rows=result.nodes.map(x=>[x.node,x.structural_dependencies.join(", ")||"없음",x.dependents.join(", ")||"없음",x.potential_prerequisite_deadlock?"검토 필요":"미탐지"]);rows.push(...result.currencies.map(x=>["재화/"+x.currency,x.declared_sources.join(", ")||"선언 없음","생산 출처 검증 불가",x.no_declared_positive_source?"공급원 미선언":"도달성 미검증"]));}
else if(mode==="checkpoint_windows"){desc="관측 시간축 "+result.time_axis+" · 체크포인트 "+result.checkpoint_count+"개 · 정확 시각 추정 없음";head=["사건","종류","마지막 미발생","최초 발생","상태"];rows=result.event_windows.map(x=>[x.id,x.type,x.last_confirmed_absent_time,x.first_confirmed_present_time,x.right_censored?"미관측/검열":"("+String(x.last_confirmed_absent_time??"-∞")+", "+x.first_confirmed_present_time+"]"]);}
else if(mode==="compare_sparse_windows"){desc="합성 시계 일치 조건 · 구간 내 "+result.within_observed_interval_count+"건 · 충돌 "+result.contradiction_count+"건";head=["관측 대상","이벤트","모델 게임초","마지막 미발생","최초 확인","판정"];rows=result.rows.map(x=>[x.label,x.event_type+"/"+x.runtime_id,x.predicted_game_seconds,x.lower_bound_open,x.upper_bound_closed,x.outcome]);}
else if(mode==="sparse_portfolio"){desc="관측 구간 설계안 추천 "+(result.recommended_id??"없음")+" · 적격 "+result.fully_observed_compatible_ids.length+"개";head=["후보","최초 시간구간 전체 일치","최악 정책 종단 재화","목표시간 정밀 적격"];rows=result.candidate_results.map(x=>[x.id,x.sparse_window_qualified?"예":"아니오",x.worst_policy_terminal_balance,x.original_exact_goal_qualified?"예":"아니오"]);}
else if(mode==="source_checkpoints"){desc="동결 원본 자료 검증 · "+result.source_game_count+"게임 · 대표 관측 "+result.observation_count+"개 · 게임 간 시계 환산 없음";head=["게임","대표 사건","관측값","단위","시간 원점","검증 원본 파일"];rows=result.observations.map(x=>[x.game,x.id,x.observed_value,x.value_unit,x.time_origin??"시각 미관측",x.source_file]);}
else if(mode==="currency_flow"){desc="신규 재화 생산과 구매 소비 · 합성 정책 동시 관측 · 원본 동등성 아님";head=["후보","신규 재화","정책","상태","생산량","환생 보상","구매 소비","초기화 손실"];rows=result.candidate_results.flatMap(c=>c.added_currencies.flatMap(a=>a.policies.map(p=>[c.candidate_id,a.currency_id,p.policy_id,p.status,p.produced,p.reset_reward,p.purchase_spend,p.reset_wiped])));}
else if(mode==="marginal_audit"){desc="한정 합성 비교 · 전체 후보에서 변경 하나 제거 · 원본 인증 없음";head=["후보","변경","판정","정책","종단 재화 차이","수동 시도 차이","자동 실행 차이"];rows=result.candidates.flatMap(c=>c.ablation_results.flatMap(a=>a.policies.length?a.policies.map(p=>[c.candidate_id,a.group+"/"+a.id,p.status,p.policy,p.terminal_balance_delta,p.manual_attempt_delta,p.automatic_action_delta]):[[c.candidate_id,a.group+"/"+a.id,a.status,"미실행",null,null,null]]));}
else if(mode==="review_design"){desc="일괄 설계 검수 "+result.status+" · 선정 "+(result.selected_id??"없음")+" · 사용자 승인 없음";head=["점검 종류","검증 결과"];rows=[["목표시간·신규 구조·신규 행동·신규 재화 실사용",result.selected_id??"조건 미통과"],["신규 재화 흐름",result.currency_flow_audit?result.currency_flow_audit.currency_flow_qualified_ids.join(", ")||"적격 후보 없음":"미실행"],["순환 선행조건",result.dependency_audit?result.dependency_audit.cycles.length:"미실행"],["설계안 재실행",result.replay_audit?result.replay_audit.matched:"미실행"],["검토 가능한 합성 설계안",result.ready_for_user_review?"예":"아니오"],["실제 게임 반영","아니오"]];}
else if(mode==="explain"){desc="적격 후보 "+(result.has_qualified_candidate?"있음":"없음")+" · 추천 "+(result.recommended_id??"없음");head=["후보","정책","목표 이벤트","관측 게임초","분류"];rows=result.candidate_explanations.flatMap(c=>Object.entries(c.policies).flatMap(([policy,p])=>p.goals.map(g=>[c.candidate_id,policy,g.event_type+"/"+g.id,g.observed,g.classification])));}
else{desc="적격 시점 "+(result.has_qualified_choice?"존재":"없음")+" · 추천 "+(result.recommended_purchase_time??"없음");head=["구매시점","실제 구매","목표 관측","오차","최종 재화"];rows=result.candidate_results.map(x=>[x.purchase_time??"미구매",x.purchase_executed?"예":"아니오",x.goal_observed,x.goal_error,x.terminal_balance]);}
el("summary").textContent=desc;el("table").replaceChildren(table(head,rows));el("result").textContent=JSON.stringify(result,null,2);renderTimeline(mode,result);}
function renderTimeline(mode,result){
 const root=el("timeline");root.replaceChildren();
 let horizon, events=[];
 if(mode==="scenario"){
  horizon=Number(result.duration_game_seconds);
  events=result.event_timeline.filter(x=>["layer_unlock","milestone","automation_activation","automation_granted","automation_speed_upgrade","automatic_reset","scheduled_reset"].includes(x.type)).map(x=>({id:x.id,type:x.type,time:x.time}));
 }else if(mode==="progression"){
  horizon=Number(result.duration_game_seconds);
  events=[...result.layers.filter(x=>x.first_time!=null).map(x=>({type:"layer_unlock",id:x.id,time:x.first_time})),...result.milestones.filter(x=>x.first_time!=null).map(x=>({type:"milestone",id:x.id,time:x.first_time})),...result.automations.filter(x=>x.first_event_times.automation_activation!=null).map(x=>({type:"automation_activation",id:x.id,time:x.first_event_times.automation_activation})),...result.resets.flatMap(x=>x.event_times.map(time=>({type:"reset",id:x.id,time})))];
 }
 if(!Number.isFinite(horizon)||horizon<0)return;
 events=events.filter(x=>Number.isFinite(Number(x.time))&&Number(x.time)>=0&&Number(x.time)<=horizon).sort((a,b)=>Number(a.time)-Number(b.time));
 const text=document.createElement("p");text.textContent=events.length?"대표 사건 "+events.length+"건 (최대 50건 표시)":"관측된 사건이 없습니다.";root.appendChild(text);
 for(const event of events.slice(0,50)){
  const row=document.createElement("div");row.className="event-row";
  const label=document.createElement("span");label.className="event-label";label.textContent=event.type+"/"+event.id;
  const track=document.createElement("span");track.className="event-track";
  const dot=document.createElement("span");dot.className="event-marker";
  dot.style.left=Math.min(99,Math.max(0,horizon===0?0:Number(event.time)/horizon*99))+"%";
  track.appendChild(dot);
  const time=document.createElement("span");time.className="event-time";time.textContent=String(event.time)+" s";
  row.append(label,track,time);root.appendChild(row);
 }
}

async function run(){el("run").disabled=true;status("분석 중");try{const mode=el("mode").value,body={mode,specification:JSON.parse(el("source").value)},r=await fetch("/evaluate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}),j=await r.json();if(!r.ok)throw Error(j.error||"실행 실패");latest=j;render(mode,j.result);el("save-result").disabled=false;status("완료 · 사용자 게임 자동 반영 없음");}catch(e){latest=null;el("save-result").disabled=true;status("오류: "+e.message)}finally{el("run").disabled=false}}
el("load").addEventListener("click",load);el("mode").addEventListener("change",load);el("run").addEventListener("click",run);
el("save-input").addEventListener("click",()=>{try{download("structure-input.json",{mode:el("mode").value,specification:JSON.parse(el("source").value)})}catch(e){status(e.message)}});
el("save-result").addEventListener("click",()=>{if(latest)download("structure-report.json",latest)});load();