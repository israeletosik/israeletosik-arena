"""ISRAELETOSIK ARENA | local Ollama practice | Python 3.10+, standard library."""

import argparse
import hashlib
import hmac
import http.client
import json
import re
import secrets
import sys
import time
from pathlib import Path


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def ollama(path, data=None):
    # Fixed loopback, no proxy, credentials, redirects, or automatic downloads.
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=180)
    try:
        conn.request("POST" if data else "GET", "/api/" + path,
                     body=canonical(data) if data else None,
                     headers={"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Ollama HTTP {response.status}. Check 'ollama list' and available memory.")
        payload = response.read(4_000_001)
        if len(payload) > 4_000_000:
            raise ValueError("Ollama response too large.")
        result = json.loads(payload)
        if not isinstance(result, dict) or result.get("error"):
            raise ValueError("Ollama could not complete this request.")
        return result
    finally:
        conn.close()


def valid_tag(tag):
    return (isinstance(tag, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_./:+-]{0,95}", tag)
            and not re.search(r"cloud|https?:|\.\.|(?:\d+\.){3}\d+", tag, re.I))


def models():
    return {m["name"]: m["digest"] for m in ollama("tags").get("models", [])
            if valid_tag(m.get("name")) and m.get("digest") and not m.get("remote_model")
            and not m.get("remote_host")}


def code(value):
    if not value:
        return secrets.token_hex(6)
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{12}", value):
        raise ValueError("Use a 12-character lowercase hexadecimal match code.")
    return value


def tasks(seed):
    # Derive identical prompts on both computers, independent of Python version.
    stream = hashlib.sha256(("logic-v1:" + seed).encode()).digest()
    a, b, c, d, e, f, g, j = [x % 89 + 11 for x in stream[:8]]
    items = [
        (f"({a} + {b}) * {c} - {d}", (a+b)*c-d),
        (f"Remainder of {a*b+c} divided by {d}", (a*b+c) % d),
        (f"How many integers from 1 to {e*f+g} inclusive are divisible by {j}?", (e*f+g)//j),
        (f"Median of these five numbers: {d}, {b}, {f}, {c}, {a}", sorted([d,b,f,c,a])[2]),
        (f"A box holds {f} red and {a} blue balls. Remove {c % f} red balls. How many balls remain?",
         f+a-c % f),
    ]
    return [(q + ". Reply with one integer only.", str(answer)) for q, answer in items]


def run(model, seed, available):
    if model not in available:
        raise ValueError("Select an exact local tag shown by 'ollama list'.")
    info = ollama("show", {"model": model})
    if info.get("remote_model") or info.get("remote_host"):
        raise ValueError("Remote models are not allowed.")
    answers = []
    for i, (prompt, _) in enumerate(tasks(seed), 1):
        print(f"{model}  {i}/5", flush=True)
        start = time.monotonic()
        result = ollama("generate", {"model": model, "prompt": prompt, "stream": False,
                                    "options": {"temperature": 0, "num_predict": 256}})
        ms = max(1, round((time.monotonic()-start)*1000))
        if not result.get("done") or result.get("remote_model") or result.get("remote_host"):
            raise ValueError("Incomplete or remote response.")
        text = result.get("response", "").strip()
        duration = result.get("eval_duration") or 0
        count = result.get("eval_count") or 0
        tps = round(count*1_000_000_000/duration) if duration and count else None
        # Never export free-form model output, hidden reasoning or prompt history.
        answer = text if re.fullmatch(r"-?[0-9]{1,6}", text) else "FORMAT"
        answers.append({"text": answer, "latency_ms": ms, "tokens_per_sec": tps})
    if models().get(model) != available[model]:
        raise ValueError("The model changed during this match.")
    return {"version": "logic-v1", "code": seed, "model_tag": model, "answers": answers}


def read_entry(path):
    with Path(path).open("rb") as src:
        data = src.read(8193)
    if len(data) > 8192:
        raise ValueError("Entry too large.")
    entry = json.loads(data)
    if (not isinstance(entry, dict) or set(entry) != {"version","code","model_tag","answers"}
            or entry["version"] != "logic-v1" or not valid_tag(entry["model_tag"])
            or not entry["code"] or code(entry["code"]) != entry["code"]
            or not isinstance(entry["answers"], list) or len(entry["answers"]) != 5):
        raise ValueError("Invalid entry.")
    for response in entry["answers"]:
        if (not isinstance(response, dict) or set(response) != {"text","latency_ms","tokens_per_sec"}
                or not isinstance(response["text"], str)
                or not re.fullmatch(r"-?[0-9]{1,6}|FORMAT", response["text"])
                or type(response["latency_ms"]) is not int or not 0 < response["latency_ms"] <= 600000
                or (response["tokens_per_sec"] is not None and
                    (type(response["tokens_per_sec"]) is not int or not 0 <= response["tokens_per_sec"] <= 10000000))):
            raise ValueError("Invalid answer or timing.")
    return entry


def save(data, suffix):
    folder = Path("arena-results")
    folder.mkdir(exist_ok=True)
    target = folder / (data["code"] + "-" + secrets.token_hex(3) + suffix)
    with target.open("x", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
    print(target.resolve())


def duel(blue, red):
    seed = blue["code"]
    if seed != red["code"] or blue == red:
        raise ValueError("Use two separate submissions with the same match code.")
    rounds = []
    sides = {"blue": blue, "red": red}
    wins = dict.fromkeys(sides, 0)
    for i, (prompt, expected) in enumerate(tasks(seed)):
        item = {"prompt": prompt, "expected": expected, "method": "exact"}
        # The comparison receives only two answer strings, with no identity or timing.
        for side, entry in sides.items():
            reply = entry["answers"][i]
            item[side] = dict(reply, score=10 if reply["text"] == expected else 0,
                              penalty_flags=["format"] if reply["text"] == "FORMAT" else [])
        a, b = item["blue"]["score"], item["red"]["score"]
        item["winner"] = "draw" if a == b else "blue" if a > b else "red"
        if a != b:
            wins[item["winner"]] += 1
        rounds.append(item)
    winner = "draw" if wins["blue"] == wins["red"] else max(wins, key=wins.get)
    payload = dict(code=seed, mode="practice", track="logic-v1", winner=winner,
                   method="exact", rounds=rounds, prev_bout_hash="0"*64)
    for side, entry in sides.items():
        def mean(key):
            values = [a[key] for a in entry["answers"] if a[key] is not None]
            return round(sum(values)/len(values)) if values else None
        payload[side] = dict(handle=side.title(), model_tag=entry["model_tag"],
                             latency_ms=mean("latency_ms"), tokens_per_sec=mean("tokens_per_sec"),
                             wins=wins[side], losses=sum(wins.values())-wins[side])
    digest = hashlib.sha256(canonical(payload)).hexdigest()
    # A practice signature belongs only to this installation. No ranked attestations.
    folder = Path.home()/".israeletosik-arena"
    folder.mkdir(mode=0o700, exist_ok=True)
    key = folder/"practice.key"
    if not key.exists():
        with key.open("xb") as out:
            key.chmod(0o600)
            out.write(secrets.token_bytes(32))
    signature = hmac.new(key.read_bytes(), digest.encode(), hashlib.sha256).hexdigest()
    print(f"Blue {wins['blue']} : {wins['red']} Red | {winner}")
    save(dict(payload, payload_sha256=digest, hmac=signature), ".practice.json")


def main():
    parser = argparse.ArgumentParser(description="Compare local Ollama models | ISRAELETOSIK ARENA")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--duel", nargs=2, metavar=("BLUE", "RED"))
    mode.add_argument("--entry", metavar="MODEL")
    mode.add_argument("--join", nargs=2, metavar=("BLUE_FILE","RED_FILE"))
    mode.add_argument("--verify", metavar="REPLAY")
    parser.add_argument("--code", help="12 hex digits from your opponent")
    args = parser.parse_args()
    if args.verify:
        with Path(args.verify).open("rb") as file:
            payload = json.loads(file.read(65536))
        signature = payload.pop("hmac")
        checksum = payload.pop("payload_sha256")
        digest = hashlib.sha256(canonical(payload)).hexdigest()
        key = (Path.home()/".israeletosik-arena"/"practice.key").read_bytes()
        if checksum != digest or not hmac.compare_digest(signature, hmac.new(key,digest.encode(),hashlib.sha256).hexdigest()):
            raise ValueError("Signature or checksum mismatch.")
        print("Local practice signature OK. Not a ranked result.")
        return
    if args.join:
        duel(*map(read_entry, args.join))
        return
    available = models()
    if not available:
        raise ValueError("No installed local models. See 'ollama list'.")
    seed = code(args.code)
    if not args.entry and not args.duel:
        tags = list(available)
        for n, tag in enumerate(tags, 1):
            print(f"{n}. {tag}")
        def choose(message, optional=False):
            value = input(message).strip()
            if optional and not value:
                return None
            if not value.isdecimal() or not 1 <= int(value) <= len(tags):
                raise ValueError("Select a number from the list.")
            return tags[int(value)-1]
        first = choose("Blue / Синий (№) > ")
        second = choose("Red / Красный (№, Enter = play with a friend / игра с другом) > ", True)
        if second:
            args.duel = [first, second]
        else:
            args.entry = first
            if not args.code:
                seed = code(input("Match code / Код друга (Enter = new / новый) > ").strip())
    print("Match code / Код боя:", seed)
    if args.entry:
        save(run(args.entry, seed, available), ".entry.json")
        return
    a,b = args.duel
    if a not in available or b not in available or available[a] == available[b]:
        raise ValueError("Choose two distinct installed models using their exact tags.")
    duel(run(a, seed, available),run(b, seed, available))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, http.client.HTTPException, TypeError, KeyError, RecursionError, EOFError) as exc:
        sys.exit(f"Arena: {exc}. Check Ollama on 127.0.0.1:11434 and your input files.")
