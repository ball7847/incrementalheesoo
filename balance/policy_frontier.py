"""Pareto comparison of user-defined policies AT a specified event in one economy.

No fixed numeric conversion between time and wealth: a faster goal may
yield lower spendable currency at the event. Non-arrivals are right-censored.
"""
from .model import amount
from .policy_portfolio import policy_portfolio


def policy_frontier(config, variants, goal, currency):
    if not isinstance(variants, dict) or set(variants)-{"policies","goals","recovery"}:
        raise ValueError("Policy frontier definitions require policies and goals")
    goals=variants.get("goals")
    if not isinstance(goals,dict) or goal not in goals:
        raise ValueError("Frontier goal must be a declared event or milestone")
    if currency not in config.get("currencies",{}):
        raise ValueError("Frontier currency must exist in economy")

    portfolio=policy_portfolio(config,variants.get("policies"),goals)
    observed=[]
    censored=[]
    for policy in portfolio["policies"]:
        time=policy["goal_times"][goal]
        if time is None:
            censored.append({
                "name":policy["name"],"goal_time_game_seconds":None,
                "currency_balance_at_goal":None,
                "censor_horizon_game_seconds":amount(config["simulation"]["duration"]),
                "status":"goal_not_reached_within_horizon"
            })
            continue
        balance=policy["goal_event_balances"][goal][currency]
        observed.append({
            "name":policy["name"],
            "goal_time_game_seconds":time,
            "currency_balance_at_goal":balance,
            "status":"event_observed"
        })
    dominated_by={}
    for candidate in observed:
        others=[
            item["name"] for item in observed
            if (item["name"]!=candidate["name"]
                and item["goal_time_game_seconds"]<=candidate["goal_time_game_seconds"]
                and item["currency_balance_at_goal"]>=candidate["currency_balance_at_goal"]
                and (item["goal_time_game_seconds"]<candidate["goal_time_game_seconds"]
                     or item["currency_balance_at_goal"]>candidate["currency_balance_at_goal"]))
        ]
        dominated_by[candidate["name"]]=sorted(others)
    nondominated=sorted(
        [item for item in observed if not dominated_by[item["name"]]],
        key=lambda row:(row["goal_time_game_seconds"],-row["currency_balance_at_goal"],row["name"])
    )
    return {
        "goal":goal,
        "currency_at_goal":currency,
        "goal_deadline_game_seconds":amount(goals[goal]),
        "time_basis":"deterministic user-economy simulator game_seconds",
        "event_balance_phase":"post-actions including goal event transaction, before next production increment",
        "objectives":[
            {"name":"goal_time_game_seconds","direction":"minimize"},
            {"name":"currency_balance_at_goal","direction":"maximize","currency":currency}
        ],
        "policy_count":len(portfolio["policies"]),
        "observed_count":len(observed),
        "right_censored_count":len(censored),
        "observed_policies":sorted(observed,key=lambda row:(row["goal_time_game_seconds"],row["name"])),
        "right_censored_policies":censored,
        "nondominated_policy_names":[item["name"] for item in nondominated],
        "nondominated_count":len(nondominated),
        "dominated_by":dominated_by,
        "observed_policy_set_only":True,
        "global_policy_optimality_proven":False,
        "original_runtime_verified":False,
        "automatic_balance_ready":False
    }
