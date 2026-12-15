"""Compare SHA-pinned ORIGINAL reset before/after fields, never synthetic timings."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
INDEX=ROOT/"growth-models/original-reset-boundaries.json"


def _sha(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def _lookup(obj, parts):
    for key in parts:
        if not isinstance(key,str) or not isinstance(obj,dict) or key not in obj:
            raise ValueError("Unknown source field path")
        obj=obj[key]
    return obj


def verify_original_reset_boundaries(index,root=ROOT):
    if not isinstance(index,dict) or set(index)!={
        "schema","sources","cases","normal_play_initial_states_verified",
        "full_original_reset_parity_verified",
        "real_time_unlock_or_reset_timestamps_verified","automatic_balance_ready"}:
        raise ValueError("Invalid original reset index schema")
    if index["schema"]!="pinned_injected_original_reset_boundaries_v1" or any(
        index[k] is not False for k in (
            "normal_play_initial_states_verified","full_original_reset_parity_verified",
            "real_time_unlock_or_reset_timestamps_verified","automatic_balance_ready")):
        raise ValueError("Unsupported whole-game claim in original reset index")
    if set(index["sources"])!={"tpt","ce","ad","shark"}:
        raise ValueError("This comparison is limited to TPT, CE, AD and Shark")
    docs={}
    for game,entry in index["sources"].items():
        if set(entry)!={"path","blob_sha","version","scope"}:
            raise ValueError("Invalid source provenance")
        path=entry["path"]
        if not isinstance(path,str) or not path.startswith("games/"+game+"/") or (
            ".." in Path(path).parts) or not path.endswith(".json"):
            raise ValueError("Unexpected source path")
        raw=(root/path).read_bytes()
        if _sha(raw)!=entry["blob_sha"]:
            raise ValueError("Pinned original reset source SHA mismatch: "+game)
        doc=json.loads(raw)
        if doc.get("game_id")!=game or doc.get("version_id")!=entry["version"] or doc.get("scope")!=entry["scope"]:
            raise ValueError("Pinned original source identity or scope mismatch")
        docs[game]=doc
    results=[]
    seen=set()
    for case in index["cases"]:
        if not isinstance(case,dict) or set(case)!={"game","id","case_selector","fields"}:
            raise ValueError("Invalid original reset case")
        game=case["game"]
        if game not in docs or case["id"] in seen:
            raise ValueError("Unknown/duplicate source reset case")
        seen.add(case["id"])
        selector=case["case_selector"]
        if game=="tpt":
            if not isinstance(selector,dict) or set(selector)!={"resetter","condition"}:
                raise ValueError("Invalid TPT reset selector")
            found=[x for x in docs[game]["scenarios"] if x["resetter"]==selector["resetter"] and x["condition"]==selector["condition"]]
        elif game=="ce":
            if not isinstance(selector,dict) or set(selector)!={"policy_id"}:
                raise ValueError("Invalid CE reset selector")
            found=[x for x in docs[game]["results"] if x["policy"]["id"]==selector["policy_id"]]
        elif game=="ad":
            if not isinstance(selector,dict) or set(selector)!={"case_id"}:
                raise ValueError("Invalid AD reset selector")
            found=[x for x in docs[game]["cases"] if x["id"]==selector["case_id"]]
        else:
            if selector != {"case_id":"first-prestige-native-dom"}:
                raise ValueError("Unknown Shark native DOM prestige selector")
            original=docs[game]
            if (original.get("normal_human_play_verified") is not False
                    or original.get("automatic_balance_ready") is not False
                    or original.get("model_level")!="M3-candidate"
                    or original.get("time_basis")!="synthetic_game_seconds"
                    or original["beforeReset"]["seconds"]!=original["afterReset"]["seconds"]
                    or original["resetAt"]!=original["afterReset"]["seconds"]):
                raise ValueError("Shark DOM prestige observation lost source scope")
            found=[{"before":original["beforeReset"],"after":original["afterReset"]}]
        if len(found)!=1:
            raise ValueError("Source reset case selector must uniquely identify a case")
        row=found[0]
        if not isinstance(case["fields"],list) or not case["fields"]:
            raise ValueError("Original reset case needs a field observation")
        observations=[]
        for field in case["fields"]:
            if not isinstance(field,dict) or set(field)!={"path","expected_before","expected_after"}:
                raise ValueError("Invalid before/after field")
            before=_lookup(row["before"],field["path"])
            after=_lookup(row["after"],field["path"])
            if before!=field["expected_before"] or after!=field["expected_after"]:
                raise ValueError("Pinned original reset observation mismatch: "+case["id"])
            observations.append({
                "field_path":".".join(field["path"]),
                "before":before,"after":after,
                "changed":before!=after,
                "source_observation_verified":True})
        results.append({
            "game":game,"id":case["id"],"selector":selector,
            "source_path":index["sources"][game]["path"],
            "source_blob_sha":index["sources"][game]["blob_sha"],
            "fields":observations,
            "normal_play_reachability_verified":False,
            "source_game_full_parity_verified":False})
    return {
        "status":"verified_source_pinned_injected_reset_boundary_cases",
        "source_game_count":len(docs),"case_count":len(results),
        "observed_field_count":sum(len(r["fields"]) for r in results),
        "cases":results,
        "real_time_reset_timestamps_verified":False,
        "full_original_reset_parity_verified":False,
        "automatic_balance_ready":False,
        "caveat":(
            "These before/after values were previously recorded using pinned source "
            "execution with injected state and mocks. Shark first Prestige used actual Chromium DOM navigation but is a single isolated policy. TPT rowReset omitted parts "
            "of full registration/UI, CE quantum reset omits browser/progression, "
            "AD reset mocks external effects. None proves normal-play reachability, "
            "first-unlock timing, or whole-game original parity."
        )}
    

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--index",type=Path,default=INDEX)
    args=p.parse_args(argv)
    data=json.loads(args.index.read_text(encoding="utf-8"))
    print(json.dumps(verify_original_reset_boundaries(data),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
