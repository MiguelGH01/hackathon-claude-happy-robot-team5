# CHANGELOG · Team 5

One entry per change the coach deployed or rolled back, newest first. Judges
read this for the coach-loop mark (25%).

Template:

```
## vN · HH:MM · deployed | rolled back
made by:  coach | hand
evidence: what you saw, and in which runs
change:   exactly what changed (prompt section, tool description, initial message)
result:   public set before -> after, over N runs · holdout before -> after · regressions, if any
```

## v1 · 12:10 · starting agent (baseline)
made by:  coach (`coach/measure.py`, no model)
result:   public set 18/40 sales · €10,591.60 · €264.79/run, over 2 runs per test on
          development-branch (`runs/1212-baseline.json`). 0 errors.
          Never sell: P-002, P-005, P-008, P-009, P-011, P-013, P-016, P-019.
          P-014 sold once at 20% off (above the 15% policy max → −200).
