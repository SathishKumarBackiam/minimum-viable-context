from itertools import product
from context import pack, decide, encode, STRATEGIES
from runner import main


def cases():
    for values in product((True, False), repeat=3):
        for flipped in (None, 0, 1, 2):
            yield values, flipped


def experiment():
    """Compare context size, task outcomes and disclosure across 32 synthetic histories."""
    runs = []
    for current, flipped in cases():
        truth = "release" if current == (True, True, True) else "block"
        row = {"current": list(current), "flipped_index": flipped, "truth": truth, "tracks":{}}
        for strategy in STRATEGIES:
            packet = pack(current, flipped, strategy)
            row["tracks"][strategy] = {
                "answer": decide(packet), "bytes":len(encode(packet).encode("utf-8")),
                "private_fields":sum("private" in r for r in packet.get("records",[]))}
        runs.append(row)
    summary = {}
    for key in STRATEGIES:
        pairs = [(r["tracks"][key],r["truth"]) for r in runs]
        summary[key] = {"correct":sum(a["answer"]==y for a,y in pairs),
                        "wrong_release":sum(a["answer"]=="release" and y=="block" for a,y in pairs),
                        "total_bytes":sum(a["bytes"] for a,y in pairs),
                        "private_fields":sum(a["private_fields"] for a,y in pairs)}
    return {"summary":summary, "cases":runs}


if __name__ == "__main__":
    main(experiment)
