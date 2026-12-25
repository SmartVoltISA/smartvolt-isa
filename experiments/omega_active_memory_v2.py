"""Ω-ACTIVE-MEMORY v2 synthetic benchmark.
Requires Python 3 and NumPy. Run: python omega_active_memory_v2.py
The experiment is a toy model, not evidence about biological memory or AGI.
"""
import csv
import numpy as np
from collections import deque

RULES = ("parity3", "and_ab", "xor_ab", "copy_a")
STEPS, CHANGE_STEP, ACCESS_DECAY, ACCESS_THRESHOLD = 600, 250, 0.992, 0.35

def rule(name, x):
    a, b, c = map(int, x)
    return {"parity3": a ^ b ^ c, "and_ab": a & b,
            "xor_ab": a ^ b, "copy_a": a}[name]

def run(seed, policy, change=True, noise=0.02):
    rng = np.random.default_rng(seed)
    true_rule = current_rule = "parity3"
    access, cusum, triggered, first_trigger = 1.0, 0.0, False, None
    recent, evidence = deque(maxlen=30), []
    false_alarm = False
    pre_ok = post_ok = post_n = access_total = updates = 0

    for t in range(1, STEPS + 1):
        if change and t == CHANGE_STEP:
            true_rule = "and_ab"
        x = rng.integers(0, 2, 3)
        y = rule(true_rule, x)
        if rng.random() < noise:
            y = 1 - y

        access = max(0.05, access * ACCESS_DECAY)
        retrieve = policy == "periodic" and t % 20 == 0

        if policy in ("surprise", "hysteresis"):
            if access < ACCESS_THRESHOLD:
                retrieve = True  # access recovery, not evidence of drift
            if access >= ACCESS_THRESHOLD:
                recent.append(int(rule(current_rule, x) != y))
                if len(recent) >= 12:
                    excess = max(0.0, float(np.mean(recent)) - (noise + 0.10))
                    cusum = max(0.0, cusum + excess)
                threshold = 0.75 if policy == "surprise" else 1.10
                if cusum >= threshold:
                    retrieve = True
                    if not triggered:
                        triggered, first_trigger = True, t

        if policy == "oracle" and change and t >= CHANGE_STEP:
            retrieve = True

        pred = rule(current_rule, x) if access >= ACCESS_THRESHOLD else int(rng.integers(0, 2))
        if t < CHANGE_STEP:
            pre_ok += int(pred == y)
        elif change:
            post_ok += int(pred == y)
            post_n += 1

        evidence.append((x.copy(), y))
        if retrieve:
            access = 1.0
            sample = evidence[-50:]
            scores = {r: float(np.mean([rule(r, xx) == yy for xx, yy in sample]))
                      for r in RULES}
            best = max(scores, key=scores.get)
            if (len(sample) >= 20 and scores[best] >= 0.94
                    and scores[best] >= scores[current_rule] + 0.12):
                current_rule = best
                updates += 1
                if change and t >= CHANGE_STEP and first_trigger is None:
                    first_trigger = t
            cusum = 0.0

        access_total += access
        if not change and triggered:
            false_alarm = True

    return {
        "policy": policy, "change": change, "noise": noise,
        "pre_accuracy": pre_ok / (CHANGE_STEP - 1),
        "post_accuracy": post_ok / post_n if change else "",
        "detected": bool(first_trigger is not None and change),
        "detection_delay": first_trigger - CHANGE_STEP if first_trigger is not None and change else "",
        "false_alarm": false_alarm, "mean_access": access_total / STEPS,
        "record_retained": True, "updates": updates, "final_rule": current_rule
    }

def main():
    policies = ("dormant", "periodic", "surprise", "hysteresis", "oracle")
    rows = []
    for p in policies:
        rows.extend(run(1000 + i, p, True) for i in range(100))
        rows.extend(run(5000 + i, p, False) for i in range(100))
    fields = ("policy", "change", "noise", "pre_accuracy", "post_accuracy",
              "detected", "detection_delay", "false_alarm", "mean_access",
              "record_retained", "updates", "final_rule")
    with open("omega_active_memory_v2_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: row[k] for k in fields} for row in rows)

    print("Noise-only stress test: noise, policy, false-alarm rate")
    for noise in (0.02, 0.05, 0.10):
        for p in ("surprise", "hysteresis", "periodic"):
            vals = [run(9000 + i, p, False, noise) for i in range(200)]
            print(noise, p, round(float(np.mean([v["false_alarm"] for v in vals])), 3))
    print("Detailed results written to omega_active_memory_v2_results.csv")

if __name__ == "__main__":
    main()
