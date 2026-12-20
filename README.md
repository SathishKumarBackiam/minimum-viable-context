# minimum-viable-context

**How much evidence does an agent need to take over a release decision?**

One failed gate is enough to block a release. A passing release needs all three. I tested whether a sender could use that difference to share fewer records without changing the decision.

Across **32 synthetic handoffs**, a rule-based receiver got all 32 decisions right with either the full packet or the smallest sufficient subset. The smaller packets used **86.6% fewer JSON bytes** in total and contained zero unrelated private fields. An even shorter, unversioned summary led to three incorrect releases.

[Compare packet sizes and outcomes](#results) · [Inspect the cases](results.json)

## Try the offline experiment

Python 3.10+ and the standard library. These commands make no external calls.

```bash
python experiment.py --case 1
python experiment.py --check
python -m unittest -v
python evaluate.py minimal
```

## Results

| Packet | Correct out of 32 | Wrong releases | Total JSON bytes | Unrelated private fields sent |
|---|---:|---:|---:|---:|
| Full handoff | 32 | 0 | 22,208 | 64 |
| Earlier unversioned summary | 26 | 3 | 2,064 | 0 |
| Current verified records | 32 | 0 | 11,408 | 32 |
| Current decision dependencies | 32 | 0 | 6,672 | 0 |
| Smallest sufficient evidence subset | 32 | 0 | 2,980 | 0 |

The smallest sufficient packets used **86.6% fewer UTF-8 bytes** than full packets in this fixture. The earlier summary used even fewer bytes but occasionally described a different state. This comparison confounds freshness and size by design. The current-dependencies row is the cleaner baseline for evaluating selective disclosure. Against it, the smallest sufficient packets used **55.3% fewer bytes**.

These counts cover the serialized input objects only. They exclude prompt overhead, tokens, output, time and money. All data is fictional. Each field marked private counts once per delivery, even if repeated. This metric does not capture inferences a recipient could draw from the selected evidence.

## Why the smaller packet works

There are eight combinations of build, approval and change-window status. The previous snapshot either matches the current state or differs on exactly one of the three flags. Together that gives 32 equally weighted histories. The summary baseline treats inherited flags as current. The other policies use records marked revision 2. A stricter receiver could decline every unversioned summary.

[The selector](context.py) searches subsets in increasing order of cardinality. It retains the first subset for which all completions of the omitted flags lead to the same decision. Each retained record includes a source and revision. Removing any retained record leaves the receiver without sufficient evidence, which the tests check.

This is **minimum among subsets of three typed records**, under a known rule and a trusted complete snapshot. A sender allowed to transmit an unsupported one-bit answer could send less. The sender already knows the rule, so the result does not establish general summarization quality or solve open-ended context selection. Source labels model provenance and have no cryptographic verification.

## Optional model evaluation

[Run the same views with GPT or Claude](EVALUATION.md). Offline previews and saved-response scoring need no credentials. No live model scores appear here. [Review the raw case outcomes](results.json).

Related work includes [Minimum-Necessary Communication](https://arxiv.org/abs/2608.01719) and [Benchmarking Task Takeover Across Agent Handoffs](https://arxiv.org/abs/2610.36523). This example uses a small enough state space to check every omitted fact.

Sathish Kumar Backiam · [xpath.io](https://xpath.io) · Built with AI assistance using synthetic data.
