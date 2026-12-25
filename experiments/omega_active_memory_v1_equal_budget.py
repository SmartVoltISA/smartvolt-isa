"""Ω-ACTIVE-MEMORY v1 equal-feedback-budget control.
Requires Python 3 and NumPy. Run: python omega_active_memory_v1_equal_budget.py
"""
import numpy as np

N_REPEATS, DECAY = 100, 0.97
def rule_outputs(x):
    a, b, c = map(int, x)
    return np.array([a ^ b ^ c, int(a == b), int(a and b), a], dtype=int)

def sample_input(rng):
    if rng.random() < 0.75:
        return np.array([rng.choice([0, 1], p=[0.8, 0.2]),
                         rng.choice([0, 1], p=[0.8, 0.2]),
                         rng.choice([0, 1], p=[0.8, 0.2])], dtype=int)
    return rng.integers(0, 2, size=3, dtype=int)

def run(condition, seed):
    rng = np.random.default_rng(seed)
    initial = np.array([sample_input(rng) for _ in range(18)])
    logw = np.zeros(4, dtype=float)
    for x in initial:
        pred = rule_outputs(x)
        y = pred[0]
        logw += np.where(pred == y, np.log(0.98), np.log(0.02 / 3))
    logw -= logw.max()
    p = np.exp(logw); p /= p.sum()

    if condition == "sparse_random":
        updates = set(rng.choice(np.arange(1, 401), size=40, replace=False).tolist())
    elif condition == "burst_after_switch":
        updates = set(range(201, 241))
    elif condition == "periodic":
        updates = set(range(10, 401, 10))
    else:
        updates = set(range(1, 401))

    history, detected = [], None
    for t in range(1, 401):
        true_rule = 0 if t <= 200 else 2
        x = sample_input(rng)
        y = rule_outputs(x)[true_rule]
        pred_rule = int(np.argmax(p))
        correct = int(rule_outputs(x)[pred_rule] == y)
        history.append((t, correct))
        logw *= DECAY
        if t in updates:
            pred = rule_outputs(x)
            logw += np.where(pred == y, np.log(0.98), np.log(0.02 / 3))
        logw -= logw.max()
        p = np.exp(logw); p /= p.sum()
        if t > 200 and detected is None and int(np.argmax(p)) == 2:
            detected = t
    return np.asarray(history), detected

def main():
    conditions = ("periodic", "sparse_random", "burst_after_switch", "continuous")
    for ci, condition in enumerate(conditions):
        runs, detections = [], []
        for rep in range(N_REPEATS):
            h, d = run(condition, 22000 + ci * 1000 + rep)
            runs.append(h)
            if d is not None: detections.append(d)
        data = np.stack(runs)
        print("{} pre={:.4f} first50={:.4f} last50={:.4f} median_detect={:.1f} detect_rate={:.4f}".format(
            condition, data[:, :200, 1].mean(), data[:, 200:250, 1].mean(),
            data[:, 350:400, 1].mean(),
            float(np.median(detections)) if detections else float("nan"),
            len(detections) / N_REPEATS))

if __name__ == "__main__":
    main()
