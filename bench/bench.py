#!/usr/bin/env python3
"""Decode speed of a running Strata server: four different prompts, N rounds.

    python bench.py --log engine.log [--url http://127.0.0.1:8090] [--rounds 2] [--tokens 450]

--log is the engine log named by "log" in the run config; the engine's own timing lines are read from it.
Standard library only. The prompts are Russian on purpose: that is what the published numbers used.
"""
import argparse, json, re, statistics, time, urllib.request

FILLER = "def step_{0}(items, limit={0}):\n    total = 0\n    for item in items[:limit]:\n        total += item * {0}\n    return total\n\n"
PROMPTS = [
    ("code", "Напиши на Python консольную программу учёта расходов: добавление, список, сумма по категориям, сохранение в JSON. С обработкой ошибок."),
    ("chat", "Объясни простыми словами, почему лёд плавает в воде, и приведи три примера из жизни."),
    ("edit", "".join(FILLER.format(i) for i in range(1, 200)) + "\n# Возьми первую функцию этого файла, перепиши её понятнее и напиши к ней 3 теста на pytest."),
    ("godot", "Напиши на GDScript для Godot 4 скрипт игрока: движение, прыжок, рывок с перезарядкой, здоровье и сигнал смерти."),
]
LINE = re.compile(r"serve: prompt (\d+) tokens.*?read in (\d+) ms.*?(\d+) generated in (\d+) ms \(([\d.]+) tok/s\)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8090")
    ap.add_argument("--log", required=True)
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--tokens", type=int, default=450)
    a = ap.parse_args()
    read = lambda: open(a.log, encoding="utf-8", errors="replace").read()
    seen = len(LINE.findall(read()))
    model = json.load(urllib.request.urlopen(a.url + "/v1/models"))["data"][0]["id"]
    for r in range(a.rounds):
        for _, text in PROMPTS:
            body = json.dumps({"model": model, "messages": [{"role": "user", "content": text}], "max_tokens": a.tokens,
                               "reasoning_effort": "low", "temperature": 0.6, "seed": 11 + r}).encode()
            urllib.request.urlopen(urllib.request.Request(a.url + "/v1/chat/completions", body, {"Content-Type": "application/json"}), timeout=300).read()
    time.sleep(1)
    rows = LINE.findall(read())[seen:]
    if len(rows) != a.rounds * len(PROMPTS):
        raise SystemExit(f"expected {a.rounds * len(PROMPTS)} timing lines in the log, found {len(rows)}: is another client using the server?")
    for i, (name, _) in enumerate(PROMPTS):
        print(f"{name:6}", " ".join(f"{float(x[4]):6.1f}" for x in rows[i::len(PROMPTS)]), "tok/s")
    print(f"ALL    {1000 * sum(int(x[2]) for x in rows) / sum(int(x[3]) for x in rows):6.1f} tok/s (tokens / time over every request)")


if __name__ == "__main__":
    main()
