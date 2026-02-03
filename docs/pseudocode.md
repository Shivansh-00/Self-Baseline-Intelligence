# SBI Pseudocode

## Baseline Builder
```
function build_baseline(user_id, texts):
    vectors = [extract_features(text) for text in texts]
    assert len(vectors) >= min_samples
    matrix = stack(vectors in fixed feature order)
    mean = mean(matrix, axis=0)
    std = std(matrix, axis=0) + epsilon
    return Baseline(user_id, mean, std)
```

## Drift Detector
```
function compare(baseline, vector):
    deltas = (vector - baseline.mean) / baseline.std
    history.append(deltas)
    smoothed = exponential_smooth(history[-window_size:])
    degraded = smoothed <= degradation_z
    sustained = all(recent windows are degraded)
    return DriftResult(deltas, smoothed, degraded, sustained)
```

## CCI Computation
```
function compute_cci(deltas, degraded):
    if count(degraded) < min_degraded_features:
        return 0
    contributions = weights * abs(negative deltas)
    score = clip(sum(contributions) / total_weight * 100)
    return score, contributions
```
