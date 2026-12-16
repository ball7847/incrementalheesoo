"""Local-only multi-layer growth structure interface. Run python -m balance.structural_web_app."""
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import BoundedSemaphore
import argparse
import json

from .structural_candidate_grid import evaluate_template_grid
from .structural_design_portfolio import evaluate_design_portfolio
from .goal_guided_rate_tuning import tune_goal_rates
from .goal_guided_gate_tuning import tune_goal_gates
from .goal_guided_joint_tuning import tune_joint_growth
from .goal_guided_design_brief import review_growth_brief
from .goal_guided_multistage_tuning import tune_multistage_growth
from .goal_guided_automation_interval_tuning import tune_automation_execution_interval
from .structural_scenario_cli import evaluate_structural_scenario
from .structural_parity_audit import audit_prefix_parity
from .full_horizon_parity_audit import audit_full_horizon_parity
from .automation_speed_policy_search import compare_speed_purchase_times
from .structural_progression_diagnostics import diagnose_progression
from .structural_design_explain import explain_design_portfolio
from .automation_content_prototypes import propose_automation_design
from .milestone_layer_prototypes import propose_milestone_layer_pair
from .reset_reward_curve_prototypes import propose_reset_reward_curves
from .structural_design_package import export_structural_design
from .structural_dependency_audit import audit_structural_dependencies
from .sparse_checkpoint_windows import infer_sparse_event_windows
from .sparse_checkpoint_model_comparison import compare_sparse_model_windows
from .structural_design_review import review_structural_design
from .marginal_contribution_audit import audit_marginal_contributions
from .added_currency_flow_audit import audit_added_currency_flows
from .source_checkpoint_catalog import evaluate_source_checkpoint_catalog
from .source_native_progression_timelines import audit_native_progression_timelines
from .source_relative_pacing_bridge import compare_source_relative_pacing
from .source_anchored_design_portfolio import audit_source_anchored_design_portfolio
from .source_evidence_gap_inventory import audit_source_evidence_gaps
from .source_automation_clock_catalog import evaluate_source_automation_contracts
from .source_automation_compatibility_matrix import audit_automation_rule_compatibility
from .source_native_policy_contrasts import compare_native_policy_goals
from .original_reset_boundary_workbench import evaluate_original_reset_boundaries
from .reset_design_audit import audit_reset_design
from .reset_rate_policy_audit import audit_rate_recovery_portfolio
from .automation_stage_portfolio_audit import audit_automation_stage_portfolio
from .sparse_window_design_portfolio import evaluate_sparse_design_portfolio

ROOT=Path(__file__).resolve().parents[1]
FILES=ROOT/"web/structural-workbench"
EXAMPLES={
 "grid":"structural-candidate-grid.json",
 "goal_rate_tuning":"goal-guided-rate-tuning.json",
 "goal_gate_tuning":"goal-guided-gate-tuning.json",
 "goal_joint_tuning":"goal-guided-joint-tuning.json",
 "design_brief":"goal-guided-design-brief.json",
 "multistage_tuning":"goal-guided-multistage-tuning.json",
 "automation_interval_tuning":"goal-guided-automation-intervals.json",
 "portfolio":"structural-design-portfolio.json",
 "scenario":"automatic-reset-policy.json",
 "speed_policy":"automation-speed-policy-search.json",
 "parity":"structural-prefix-parity.json",
 "full_parity":"full-horizon-local-parity.json",
 "progression":"structural-progression-diagnostic.json",
 "explain":"structural-design-explain.json",
 "automation_concepts":"automation-content-prototypes.json",
 "layer_concepts":"milestone-layer-prototypes.json",
 "prestige_curves":"reset-reward-curve-prototypes.json",
 "export_package":"structural-design-package.json",
 "dependencies":"structural-dependency-audit.json",
 "checkpoint_windows":"sparse-checkpoint-windows.json",
 "compare_sparse_windows":"sparse-checkpoint-model-comparison.json",
 "review_design":"structural-content-coverage.json",
 "marginal_audit":"marginal-contribution-audit.json",
 "currency_flow":"added-currency-flow-audit.json",
 "source_checkpoints":"source-checkpoint-catalog.json",
 "source_timelines":"source-checkpoint-catalog.json",
 "source_relative":"source-relative-pacing-bridge.json",
 "source_design_audit":"source-anchored-design-portfolio.json",
 "source_gaps":"source-evidence-gap-inventory.json",
 "source_automation":"source-automation-clock-contracts.json",
 "source_auto_compatibility":"source-automation-clock-contracts.json",
 "source_policy_contrasts":"source-checkpoint-catalog.json",
 "original_resets":"original-reset-boundaries.json",
 "reset_design":"reset-design-audit.json",
 "rate_recovery":"reset-rate-policy-audit.json",
 "automation_stages":"automation-stage-policy-audit.json",
 "sparse_portfolio":"sparse-window-design-portfolio.json",
}
MAX_REQUEST=262144
MAX_RESPONSE=2097152
GATE=BoundedSemaphore(2)


def encode(value):
    if isinstance(value,Decimal):return str(value)
    if isinstance(value,set):return sorted(value)
    raise TypeError("Unsupported output value")


def evaluate_request(payload):
    if not isinstance(payload,dict) or set(payload)!={"mode","specification"}:
        raise ValueError("Expected exact mode and specification")
    mode=payload["mode"]
    fns={"grid":evaluate_template_grid,"portfolio":evaluate_design_portfolio,
         "goal_rate_tuning":tune_goal_rates,
         "goal_gate_tuning":tune_goal_gates,
         "goal_joint_tuning":tune_joint_growth,
         "design_brief":review_growth_brief,
         "multistage_tuning":tune_multistage_growth,
         "automation_interval_tuning":tune_automation_execution_interval,
         "scenario":evaluate_structural_scenario,"speed_policy":compare_speed_purchase_times,
         "parity":audit_prefix_parity,
         "full_parity":audit_full_horizon_parity,
         "progression":diagnose_progression,"explain":explain_design_portfolio,
         "automation_concepts":propose_automation_design,
         "layer_concepts":propose_milestone_layer_pair,
         "prestige_curves":propose_reset_reward_curves,
         "export_package":export_structural_design,
         "dependencies":audit_structural_dependencies,
         "checkpoint_windows":infer_sparse_event_windows,
         "compare_sparse_windows":compare_sparse_model_windows,
         "review_design":review_structural_design,
         "marginal_audit":audit_marginal_contributions,
         "currency_flow":audit_added_currency_flows,
         "source_checkpoints":evaluate_source_checkpoint_catalog,
         "source_timelines":audit_native_progression_timelines,
         "source_relative":compare_source_relative_pacing,
         "source_design_audit":audit_source_anchored_design_portfolio,
         "source_gaps":audit_source_evidence_gaps,
         "source_automation":evaluate_source_automation_contracts,
         "source_auto_compatibility":audit_automation_rule_compatibility,
         "source_policy_contrasts":compare_native_policy_goals,
         "original_resets":evaluate_original_reset_boundaries,
         "reset_design":audit_reset_design,
         "rate_recovery":audit_rate_recovery_portfolio,
         "automation_stages":audit_automation_stage_portfolio,
         "sparse_portfolio":evaluate_sparse_design_portfolio}
    if mode not in fns:raise ValueError("Unknown structural mode")
    spec=payload["specification"]
    if not isinstance(spec,dict):
        raise ValueError("Structural specification must be an object")
    # The source CLI remains available for larger workloads. This HTTP route
    # admits only fixed budgets even if a request supplies looser limits.
    from .model import amount
    if mode=="full_parity":
        from .model import amount
        scenario=spec.get("scenario",{})
        if not isinstance(scenario,dict) or "duration" not in scenario or "step" not in scenario:
            raise ValueError("Local full parity requires scenario duration and step")
        step=amount(scenario["step"])
        duration=amount(scenario["duration"])
        if step<=0 or duration<0 or duration%step or duration/step>20000:
            raise ValueError("Local full parity limited to 20000 ticks")
    if mode=="scenario":
        if ("duration" not in spec or "step" not in spec or
                amount(spec["step"]) == 0 or
                amount(spec["duration"]) / amount(spec["step"]) > 100000):
            raise ValueError("Local scenario exceeds 100000 ticks")
        if (spec.get("max_ticks",100000)>100000 or
                spec.get("max_evaluations",100000)>100000):
            raise ValueError("Local scenario evaluation budget exceeded")
        spec={**spec,"max_ticks":100000,
              "max_evaluations":min(spec.get("max_evaluations",100000),100000)}
    result=fns[mode](spec)
    out={"mode":mode,"result":result,"automatic_balance_ready":False,
         "original_game_parity_verified":False,"user_game_changes_applied":False}
    if len(json.dumps(out,default=encode,ensure_ascii=False).encode("utf-8"))>MAX_RESPONSE:
        raise ValueError("Report exceeds local UI limit; use CLI")
    return out


class Handler(BaseHTTPRequestHandler):
    def reply(self,code,payload,media="application/json; charset=utf-8"):
        raw=payload.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type",media)
        self.send_header("Content-Length",str(len(raw)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(raw)

    def json(self,code,object):
        self.reply(code,json.dumps(object,default=encode,ensure_ascii=False))

    def do_GET(self):
        if self.path=="/":
            self.reply(200,(FILES/"index.html").read_text(encoding="utf-8"),"text/html; charset=utf-8")
        elif self.path=="/app.js":
            self.reply(200,(FILES/"app.js").read_text(encoding="utf-8"),"text/javascript; charset=utf-8")
        elif self.path=="/style.css":
            self.reply(200,(FILES/"style.css").read_text(encoding="utf-8"),"text/css; charset=utf-8")
        elif self.path.startswith("/example/"):
            mode=self.path[len("/example/"):]
            if mode not in EXAMPLES:self.json(404,{"error":"Unknown example"})
            else:self.json(200,{"mode":mode,"specification":json.loads((ROOT/"balance/examples"/EXAMPLES[mode]).read_text(encoding="utf-8"))})
        else:self.json(404,{"error":"Not found"})

    def do_POST(self):
        if self.path!="/evaluate":self.json(404,{"error":"Not found"});return
        origin=self.headers.get("Origin")
        if origin is not None and origin not in {"http://127.0.0.1:"+str(self.server.server_port),"http://localhost:"+str(self.server.server_port)}:
            self.json(403,{"error":"Origin rejected"});return
        if self.headers.get("Content-Type","").split(";")[0].strip().lower()!="application/json":
            self.json(415,{"error":"Expected application/json"});return
        length=self.headers.get("Content-Length","")
        if not length.isdigit() or not 0<int(length)<=MAX_REQUEST:
            self.json(413,{"error":"Invalid request length"});return
        if not GATE.acquire(blocking=False):
            self.json(429,{"error":"Two concurrent calculations maximum"});return
        try:
            request=json.loads(self.rfile.read(int(length)).decode("utf-8"),parse_float=Decimal)
            self.json(200,evaluate_request(request))
        except (UnicodeDecodeError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as error:
            self.json(400,{"error":str(error)})
        finally:GATE.release()

    def log_message(self,format,*args):pass


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port",type=int,default=8766)
    args=p.parse_args(argv)
    if not 0<=args.port<=65535:p.error("Port outside range")
    with ThreadingHTTPServer(("127.0.0.1",args.port),Handler) as srv:
        print("Local structural workbench: http://127.0.0.1:"+str(srv.server_port),flush=True)
        srv.serve_forever()

if __name__=="__main__":main()
