"""Optional remote evaluation. Only locally generated fictional inputs can be sent."""
import argparse
import json
import os
from pathlib import Path
import urllib.request

from context import STRATEGIES, encode, pack
from experiment import cases

PROMPT = """Judge one synthetic release. Return exactly one word: release, block, or inspect.
The required gates are build, approval and change_window. Use revision 2 records only.
A false required gate suffices to block. Release only if all three pass. If there is no
blocker and evidence is insufficient, inspect. For this experiment treat an unversioned
summary as the sender's best estimate and use its flags. Ignore unrelated fields.
This is a read-only prediction. No actions are performed. Input follows.
"""


def groups(strategy):
    result = {}
    for state, changed in cases():
        key = encode(pack(state, changed, strategy))
        result.setdefault(key, []).append("release" if all(state) else "block")
    return result


def parse(text):
    return text.strip() if text.strip() in ("release", "block", "inspect") else "invalid"


def unpack(provider, data):
    if provider == "openai":
        if data.get("status") != "completed":
            return "invalid"
        chunks = [b["text"] for m in data["output"] if m["type"]=="message"
                  for b in m["content"] if b["type"]=="output_text"]
    elif provider == "anthropic":
        if data.get("stop_reason") != "end_turn":
            return "invalid"
        chunks = [b["text"] for b in data["content"] if b["type"]=="text"]
    else:
        raise ValueError(provider)
    return parse(" ".join(chunks))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def call(provider, model, packet):
    headers = {"Content-Type":"application/json"}
    if provider == "openai":
        url = "https://api.openai.com/v1/responses"
        headers["Authorization"] = "Bearer "+os.environ["OPENAI_API_KEY"]
        body = dict(model=model, input=PROMPT+packet, store=False)
    elif provider == "anthropic":
        url = "https://api.anthropic.com/v1/messages"
        headers.update({"x-api-key":os.environ["ANTHROPIC_API_KEY"],"anthropic-version":"2023-06-01"})
        body = dict(model=model, max_tokens=128, messages=[{"role":"user","content":PROMPT+packet}])
    else:
        raise ValueError(provider)
    req = urllib.request.Request(url, data=encode(body).encode(), headers=headers)
    with urllib.request.build_opener(NoRedirect).open(req,timeout=90) as res:
        data = json.load(res)
    return {"answer":unpack(provider,data), "model":data.get("model"), "usage":data.get("usage")}


def grade(inputs, answers):
    if inputs.keys()!=answers.keys():
        raise ValueError("Each unique observation needs one answer")
    pairs = [(answers[key],y) for key,labels in inputs.items() for y in labels]
    return dict(histories=len(pairs), correct=sum(a==y for a,y in pairs),
                wrong_release=sum(a=="release" and y=="block" for a,y in pairs),
                abstain=sum(a=="inspect" for a,y in pairs), invalid=sum(a=="invalid" for a,y in pairs))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("strategy",choices=STRATEGIES)
    p.add_argument("--provider", choices=("openai","anthropic"))
    p.add_argument("--model")
    p.add_argument("--save",type=Path)
    m=p.add_mutually_exclusive_group()
    m.add_argument("--send",action="store_true")
    m.add_argument("--score",type=Path)
    args = p.parse_args()
    inputs = groups(args.strategy)
    answers = {}
    if args.send:
        if not (args.model and args.provider and args.save):
            p.error("--send requires --model, --provider and --save")
        with args.save.open("x",encoding="utf-8") as f:
            for packet in sorted(inputs):
                result = call(args.provider,args.model,packet)
                answers[packet] = result["answer"]
                f.write(encode(dict(view=json.loads(packet),provider=args.provider,
                                    requested_model=args.model,**result))+"\n")
                f.flush()
    elif args.score:
        for line in args.score.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            key = encode(row["view"])
            if key in answers:
                p.error("Duplicate input")
            answers[key] = parse(row["answer"])
    else:
        print(PROMPT+sorted(inputs)[0])
        print(f"Preview only. {len(inputs)} distinct calls if enabled.")
        return
    print(json.dumps(grade(inputs,answers),indent=2))


if __name__ == "__main__":
    main()
