# slo-burn

A small interactive script that calculates burn-rate alarm thresholds from an SLO, based on the single-window alerting strategy from the [Google SRE Workbook](https://sre.google/workbook/alerting-on-slos/).

## Development

```
uv run mypy slo-burn.py
```

## Usage

```
uv run slo-burn.py
```

Or without uv (no dependencies to install):

```
python3 slo-burn.py
```

You'll be prompted for:

1. **Alarm type** — `InternalErrorAlarm` (5xx) or `BadRequestAlarm` (4xx)
2. **Error rate budget** — your SLO expressed as a decimal (e.g. `0.001` for 0.1%)
3. For `BadRequestAlarm`, whether to include the critical tier (optional, since 4xx errors are often client-side)

The script outputs YAML-ready alarm configurations for each burn rate tier.

## Example

```
  1) InternalErrorAlarm
  2) BadRequestAlarm
Alarm type: 1
Error rate budget (e.g. 0.001 for 0.1%): 0.001

# 0.1% error rate budget, 30-day window

- type: InternalErrorAlarm  # 15x burn rate, exhausts budget in 2d
  severity: critical
  parameters:
    threshold: 0.015  # 15 × 0.001
    evaluationPeriods: 5  # 5m window

- type: InternalErrorAlarm  # 6x burn rate, exhausts budget in 5d
  severity: major
  parameters:
    threshold: 0.006  # 6 × 0.001
    evaluationPeriods: 30  # 30m window

- type: InternalErrorAlarm  # 1x burn rate, exhausts budget in 30d
  severity: minor
  parameters:
    threshold: 0.001  # 1 × 0.001
    evaluationPeriods: 360  # 6h window
```

## Burn rate tiers

| Severity | Burn rate | Window  | Budget exhausted in |
| -------- | --------- | ------- | ------------------- |
| critical | 15×       | 5 min   | 2 days              |
| major    | 6×        | 30 min  | 5 days              |
| minor    | 1×        | 6 hours | 30 days             |

Tiers are sourced from Table 5.1 of the SRE Workbook. The SLO window is fixed at 30 days.
