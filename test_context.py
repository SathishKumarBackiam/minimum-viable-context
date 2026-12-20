import unittest
from context import certificate, decide, pack, STRATEGIES
from experiment import experiment, cases
from evaluate import groups, grade, unpack


class ContextTests(unittest.TestCase):
    def test_subset_suffices(self):
        for state,flip in cases():
            view = pack(state,flip,"minimal")
            self.assertEqual(decide(view), "release" if all(state) else "block")
            self.assertEqual(len(view["records"]), 3 if all(state) else 1)
            for i in range(len(view["records"])):
                cut = view["records"][:i]+view["records"][i+1:]
                self.assertEqual(decide({"records":cut}), "inspect")

    def test_exclude_unrelated(self):
        for state,flip in cases():
            for key in ("dependencies","minimal"):
                self.assertTrue(all("private" not in x for x in pack(state,flip,key)["records"]))

    def test_changed_snapshot_can_mislead(self):
        p = pack((True,False,True),1,"summary")
        self.assertEqual(decide(p),"release")
        self.assertEqual(decide(p, trust_summary=False),"inspect")

    def test_missing_sender_inputs(self):
        with self.assertRaises(ValueError):
            certificate([])

    def test_current_contradiction(self):
        p = pack((True,True,True),None,"full")
        p["records"].append({"gate":"build","pass":False,"revision":2})
        self.assertEqual(decide(p),"inspect")

    def test_no_answer_leak(self):
        for strategy in STRATEGIES:
            g = groups(strategy)
            self.assertEqual(sum(map(len,g.values())),32)
            self.assertFalse(any('"truth"' in k for k in g))

    def test_partial_batch(self):
        with self.assertRaises(ValueError):
            grade(groups("full"),{})

    def test_score_and_ambiguity(self):
        g = groups("summary")
        self.assertEqual(grade(g, {k:"inspect" for k in g})["abstain"],32)
        self.assertTrue(any(len(set(labels)) > 1 for labels in g.values()))

    def test_offline_responses(self):
        self.assertEqual(unpack("anthropic",{"stop_reason":"end_turn",
                        "content":[{"type":"text","text":"block"}]}),"block")
        self.assertEqual(unpack("openai",{"status":"completed","output":[{"type":"message",
                        "content":[{"type":"output_text","text":"release"}]}]}),"release")
        self.assertEqual(unpack("openai",{"status":"incomplete"}),"invalid")

    def test_full_dataset(self):
        self.assertEqual(len(experiment()["cases"]),32)
