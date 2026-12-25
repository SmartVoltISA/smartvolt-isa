"""Ω-ACTIVE-MEMORY v1 — synthetic active-memory/environment-drift experiment.
Requires Python 3 and NumPy. Run: python omega_active_memory_v1.py
This is a toy benchmark, not a model of human memory or a general AGI test.
"""
import numpy as np

N_REPEATS, N_STEPS, SWITCH_STEP = 100, 400, 200
DECAY, LIKELIHOOD_CORRECT = 0.97, 0.98
INITIAL_EXAMPLES, BASE_SEED = 18, 12000

def rule_outputs(x):
    a, b, c = map(int, x)
    return np.array([a ^ b ^ c, int(a == b), int(a and b), a], dtype=int)

def sample_input(rng, balanced=False):
    if balanced:
        return rng.integers(0, 2, size=3, dtype=int)
    if rng.random() < 0.75:
        return np.array([
            rng.choice([0, 1], p=[0.8, 0.2]),
            rng.choice([0, 1], p=[0.8, 0.2]),
            rng.choice([0, 1], p=[0.8, 0.2]),
        ], dtype=int)
    return rng.integers(0, 2, size=3, dtype=int)

def run_condition(condition, seed):
    rng = np.random.default_rng(seed)
    initial_x = np.array([sample_input(rng) for _ in range(INITIAL_EXAMPLES)])
    log_weights = np.zeros(4, dtype=float)
    for x in initial_x:
        predictions = rule_outputs(x)
        observed = predictions[0]
        log_weights += np.where(predictions == observed,
            np.log(LIKELIHOOD_CORRECT),
            np.log((1.0 - LIKELIHOOD_CORRECT) / 3.0))
    log_weights -= log_weights.max()
    probabilities = np.exp(log_weights)
    probabilities /= probabilities.sum()
    history, detected_switch = [], None

    for step in range(1, N_STEPS + 1):
        true_rule = 0 if step <= SWITCH_STEP else 2
        x = sample_input(rng, balanced=(condition == "diverse"))
        observed = rule_outputs(x)[true_rule]
        predicted_rule = int(np.argmax(probabilities))
        correct = int(rule_outputs(x)[predicted_rule] == observed)
        history.append((step, correct, predicted_rule, true_rule))

        log_weights *= DECAY
        should_update = (condition in ("continuous", "diverse")
                         or (condition == "periodic" and step % 10 == 0))
        if should_update:
            predictions = rule_outputs(x)
            log_weights += np.where(predictions == observed,
                np.log(LIKELIHOOD_CORRECT),
                np.log((1.0 - LIKELIHOOD_CORRECT) / 3.0))
        log_weights -= log_weights.max()
        probabilities = np.exp(log_weights)
        probabilities /= probabilities.sum()

        if step > SWITCH_STEP and detected_switch is None and int(np.argmax(probabilities)) == 2:
            detected_switch = step
    return np.asarray(history), detected_switch

def main():
    conditions = ("dormant", "periodic", "continuous", "diverse")
    for condition_index, condition in enumerate(conditions):
        runs, detection_steps = [], []
        for repeat in range(N_REPEATS):
            seed = BASE_SEED + condition_index * 1000 + repeat
            history, detected = run_condition(condition, seed)
            runs.append(history)
            if detected is not None:
                detection_steps.append(detected)
        data = np.stack(runs)
        before = data[:, :SWITCH_STEP, 1].mean()
        early_after = data[:, SWITCH_STEP:SWITCH_STEP + 50, 1].mean()
        late_after = data[:, -50:, 1].mean()
        median_detection = float(np.median(detection_steps)) if detection_steps else float("nan")
        detection_rate = len(detection_steps) / N_REPEATS
        print("{} before={:.4f} early_after={:.4f} late_after={:.4f} median_detection={:.1f} detection_rate={:.4f}".format(
            condition, before, early_after, late_after, median_detection, detection_rate))

if __name__ == "__main__":
    main()
