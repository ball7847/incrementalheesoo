"""Observe action-level recovery after executed prestige, censor at next reset."""
def summarize_action_recovery(resets, events, horizon):
    markers=[(i,e) for i,e in enumerate(events)
             if e["type"] in ("scheduled_reset","automatic_reset")]
    if len(markers)!=len(resets):
        raise ValueError("Reset observation count differs from event markers")
    windows=[]
    for i,(start,marker) in enumerate(markers):
        reset=resets[i]
        if (marker["time"],marker["type"],marker["id"],marker["count"]) != (
             reset["time"],reset["kind"],reset["reset_id"],reset["count"]):
            raise ValueError("Reset sequence does not match audited state changes")
        next_reset=i+1<len(markers)
        end_idx=markers[i+1][0] if next_reset else len(events)
        end_time=markers[i+1][1]["time"] if next_reset else horizon
        if end_time<reset["time"]:raise ValueError("Reset windows not chronological")
        targets=[]
        for t in reset["targets"]:
            if t["group"]!="action":continue
            before,after=t["before"],t["after"]
            if any(type(level) is not int or level<0 for level in (before,after)):
                raise ValueError("Invalid action levels in reset audit")
            status="preserved_or_already_recovered" if after>=before else None
            recovery=reset["time"] if status else None
            if status is None:
                for event in events[start+1:end_idx]:
                    typ=event["type"]
                    action=(event["id"] if typ=="manual_action_purchase" else
                            event["target"] if typ=="automatic_action" else None)
                    if action==t["id"] and event["level"]>=before:
                        status="recovered_by_purchase"
                        recovery=event["time"]
                        break
            if status is None:
                status="censored_by_next_reset" if next_reset else "right_censored_at_horizon"
            targets.append({
                "action_id":t["id"],"before_level":before,
                "immediate_after_level":after,"status":status,
                "recovered_at_game_seconds":recovery,
                "recovery_duration_game_seconds":(
                    recovery-reset["time"] if recovery is not None else None),
                "observed_until_game_seconds":end_time,
                "human_input_saving_proven":False,
            })
        windows.append({
            "reset_id":reset["reset_id"],"reset_number":reset["count"],
            "reset_game_seconds":reset["time"],"window_end_game_seconds":end_time,
            "end_is_next_reset":next_reset,"actions":targets,
            "source_game_parity_verified":False,
        })
    return windows
