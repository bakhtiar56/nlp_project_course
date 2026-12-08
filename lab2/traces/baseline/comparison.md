# Baseline (Lab 1 agent) vs harness — same Scenario A input

| metric | harness | baseline |
|---|---|---|
| success | completed (criteria checked) | no (RuntimeError: safety cap reached (tokens 1575471, calls 12)) |
| peak context (actual input tokens) | 33352 | 622102 |
| total tokens in/out | 1250713/40012 | 1569068/6403 |
| model calls / tool calls | 55/170 | 12/41 |
| time (s) | 398.7 | 108.1 |
| KEY FACTs K1-K8 in result | 8/8 | 0/8 |
| disputed claims identified (5) | 3/5 | 0/5 |
| compactions | 3 | 0 |
| evidence records (verified quotes) | 42 | 0 |

Harness facts: {'K1': True, 'K2': True, 'K3': True, 'K4': True, 'K5': True, 'K6': True, 'K7': True, 'K8': True}
Harness disputes: {'H-17': True, 'H-29': True, 'H-41': False, 'H-52': False, 'V-3': True}
Baseline facts: {'K1': False, 'K2': False, 'K3': False, 'K4': False, 'K5': False, 'K6': False, 'K7': False, 'K8': False}
Baseline disputes: {'H-17': False, 'H-29': False, 'H-41': False, 'H-52': False, 'V-3': False}
