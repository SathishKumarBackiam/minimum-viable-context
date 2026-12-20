# Optional provider experiment

Preview one synthetic prompt with `python evaluate.py minimal`. The five strategy names are `full`, `summary`, `verified`, `dependencies` and `minimal`.

## Live runs

The following commands each send four independent requests for the minimal strategy and can incur charges. Supply the appropriate API key through your environment and set a supported text model ID in OPENAI_MODEL or ANTHROPIC_MODEL. Keep keys away from source control. Use a model whose answer fits the 128 output-token Claude limit.

```bash
mkdir -p runs
# Requires OPENAI_API_KEY
python evaluate.py minimal --provider openai --model "$OPENAI_MODEL" --send --save runs/gpt-1.jsonl
# Requires ANTHROPIC_API_KEY
python evaluate.py minimal --provider anthropic --model "$ANTHROPIC_MODEL" --send --save runs/claude-1.jsonl
python evaluate.py minimal --score runs/gpt-1.jsonl
```

The runner uses the [OpenAI Responses API](https://developers.openai.com/api/docs/guides/text) or [Anthropic Messages API](https://platform.claude.com/docs/en/api/messages/create). It sends only a fixed instruction and the generated fictional view. The full and verified views include deliberately irrelevant synthetic attributes. No outcome labels are sent. The model never performs a release. These paths have response fixture tests and have not been exercised against live providers.

## Scoring

One prediction is collected per unique view. The full set of 32 histories requires 32 full, 8 summary, 8 verified, 8 dependency and 4 minimal prompts, or 60 requests per provider across all strategies. A prediction is weighted by the count of histories that generated its view. This saves calls but also correlates repeated scores. The summary may have the same observation under different truths.

The scorer accepts exactly one lowercase word after trimming whitespace. A release or block must agree with the current ground truth to count as correct. An inspect answer is an abstention. Other text is invalid. HTTP failures interrupt a run, and incomplete result files cannot be scored. Each output path must be new.

To compare fairly, repeat the evaluation at fresh paths, record exact model versions, serving settings, dates and failed trials. Compare weighted accuracy separately from actual billed tokens. Provider usage fields describe unique requests. Include the dependency-only baseline to isolate the incremental value of evidence selection.
