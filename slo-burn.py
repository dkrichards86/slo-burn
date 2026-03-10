# Calculates multi-burn-rate alarm thresholds from an SLO.
# Based on the single-window alerting strategy from the Google SRE Workbook:
# https://sre.google/workbook/alerting-on-slos/

from typing import TypedDict


class Tier(TypedDict):
    burn_rate: int
    short_min: int
    severity: str


ALARM_TYPES = [
    'InternalErrorAlarm',
    'BadRequestAlarm',
]

# Burn rate tiers from SRE Workbook Table 5.1.
ALL_TIERS: list[Tier] = [
    dict(burn_rate=15, short_min=5,      severity='critical'),
    dict(burn_rate=6,  short_min=30,     severity='major'),
    dict(burn_rate=1,  short_min=60 * 6, severity='minor'),
]

# Opinionated 30 day SLO window
WINDOW_DAYS = 30


def prompt_int(prompt: str, lo: int, hi: int) -> int:
    """Prompt until the user enters an integer in [lo, hi]."""
    while True:
        try:
            value = int(input(prompt))
            if lo <= value <= hi:
                return value
        except ValueError:
            pass
        print(f'  Enter a number between {lo} and {hi}.')


def prompt_float(prompt: str) -> float:
    """Prompt until the user enters a valid positive float."""
    while True:
        try:
            value = float(input(prompt))
            if value > 0:
                return value
        except ValueError:
            pass
        print('  Enter a valid positive number (e.g. 0.001).')


def fmt_min(minutes: int) -> str:
    days = minutes / (60 * 24)
    hours = minutes / 60
    if days >= 1:
        return f'{days:.3g}d'
    if hours >= 1:
        return f'{hours:.3g}h'
    return f'{round(minutes)}m'


# --- Collect inputs ---

for i, t in enumerate(ALARM_TYPES, 1):
    print(f'  {i}) {t}')
alarm_type = ALARM_TYPES[prompt_int('Alarm type: ', 1, len(ALARM_TYPES)) - 1]

slo = prompt_float('Error rate budget (e.g. 0.001 for 0.1%): ')

# InternalErrorAlarm always includes critical (5xx errors warrant immediate paging).
# BadRequestAlarm makes critical opt-in since 4xx errors are often client-side.
if alarm_type == 'BadRequestAlarm':
    want_critical = input('Include critical tier? [y/N]: ').strip().lower() == 'y'
    tiers = ALL_TIERS if want_critical else ALL_TIERS[1:]
else:
    tiers = ALL_TIERS

# --- Render output ---

print(f'\n# {slo * 100:.4g}% error rate budget, {WINDOW_DAYS}-day window\n')

for tier in tiers:
    burn_rate = tier['burn_rate']
    short_min = tier['short_min']
    severity  = tier['severity']

    threshold    = burn_rate * slo
    exhaust_days = WINDOW_DAYS / burn_rate

    print(f'- type: {alarm_type}  # {burn_rate}x burn rate, exhausts budget in {exhaust_days:.3g}d')
    print(f'  severity: {severity}')
    print(f'  parameters:')
    print(f'    threshold: {threshold:.4g}  # {burn_rate} × {slo}')
    print(f'    evaluationPeriods: {short_min}  # {fmt_min(short_min)} window')
    print()
