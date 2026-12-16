import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from integrations.poketree.model import load_reference,Model
from integrations.poketree.reporting import audit_dependencies
import importlib.util

SYNC_PATH=Path(__file__).resolve().parents[1]/"integrations/poketree/sync-status.py"
spec=importlib.util.spec_from_file_location("poketree_sync",SYNC_PATH)
sync=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class SyncSafety(unittest.TestCase):
    def test_species_can_be_added_to_read_only_snapshot(self):
        base=load_reference()
        cloned=json.loads(json.dumps(base))
        cloned["species"].append({"id":"testmon","name":"테스트몬","types":["normal"],"requires":{"tree":18}})
        m=Model(cloned)
        self.assertEqual(len(m.species),len(base["species"])+1)
        self.assertEqual(len(m.eligible(__import__("integrations.poketree.model",fromlist=["State"]).State())),0)
        self.assertTrue(audit_dependencies(m)["all_open"])

    def test_invalid_source_identity_is_rejected(self):
        base=load_reference()
        with TemporaryDirectory() as root:
            a,b=Path(root)/"old.json",Path(root)/"new.json"
            a.write_text(json.dumps(base),encoding="utf-8")
            for field,value in (("commit","not-a-commit"),("repository","another/repository")):
                candidate=json.loads(json.dumps(base))
                candidate["source"][field]=value
                b.write_text(json.dumps(candidate),encoding="utf-8")
                with self.assertRaises(ValueError):
                    sync.inspect(a,b)

    def test_metadata_only_patch_is_not_a_new_rules_pr(self):
        base=load_reference()
        with TemporaryDirectory() as root:
            a,b=Path(root)/"a.json",Path(root)/"b.json"
            a.write_text(json.dumps(base),encoding="utf-8")
            altered=json.loads(json.dumps(base))
            altered["source"]["commit"]="f"*40
            b.write_text(json.dumps(altered),encoding="utf-8")
            result=sync.inspect(a,b)
            self.assertFalse(result["changed"])
            self.assertTrue(result["metadata_only"])
            altered["species"][0]["requires"]["tree"]=int(altered["species"][0]["requires"]["tree"])+1
            b.write_text(json.dumps(altered),encoding="utf-8")
            self.assertTrue(sync.inspect(a,b)["changed"])
            altered["source"]["logic_fingerprints"]["game.js"]="00000000"
            b.write_text(json.dumps(altered),encoding="utf-8")
            with self.assertRaises(ValueError):sync.inspect(a,b)


if __name__=="__main__": unittest.main()
