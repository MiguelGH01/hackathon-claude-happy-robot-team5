# TODO

- [ ] **Common results format** (coach ↔ Daniel's dashboard). Agree once
  Daniel commits the dashboard. Draft: `runs/<cycle>/<branch>.json`, one row
  per run: `test, run_id, sale, fee, setup, revenue, northstar`.
- [ ] Holdout suite: María's new tests go in a `holdout` suite the diagnosis
  never reads.
- [ ] **Holdout in HappyRobot:** `holdout/buyers.json` (María) still has to be
  created as adversarial tests on `development-branch` (names `H-…`, `S-…`) so
  `measure.py --prefix H-` can run them. Until then `decide.py`'s gate fails
  with "no holdout measured" and nothing ships.
- [ ] **Merge blocker to check before the first ship:** `development-branch`
  has a working commit ahead of its head (uncommitted edits, maybe the tests).
  The starter README says merge then fails with "Commit or discard the target
  branch's working changes".
