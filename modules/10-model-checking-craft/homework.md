# Module 10 homework

## 1. Repair the job queue (60 min)

Work on a copy of `JobQueue.tla`.

1. Run `JobQueue.witness.cfg` and convince yourself the queue can never
   drain with 2 workers and 3 jobs. Change the config to 3 workers and 3
   jobs. What happens to the witness? Why does that make the bug so easy to
   miss in testing?
2. Find the typo in `DoneJobsReleased` and fix it. Which invariant fails
   now? Read the trace.
3. Fix the real bug. Re-run both configs: the main one must pass, and the
   witness must now be **violated**.
4. Write one more witness of your own, for a different capability (for
   example: a job can be attempted twice).

## 2. Mutation testing by hand (30 min)

On your repaired spec, apply each mutation, predict which check notices,
and run TLC.

1. `Claim` drops the `IsFree(w)` guard.
2. `Crash` forgets to reset `owner`.
3. `Finish` drops the `owner[j] = w` guard.
4. `Claim` is removed from `Next`.

Only one of the four is caught by an existing invariant. For each of the
others: does a witness or the state count give it away? If not, what check
would you add?

## 3. Symmetry (30 min)

1. Make a config for the repaired spec with `Workers = {w1, w2}` as model
   values and `SYMMETRY WorkerSymmetry`. Compare state counts with and
   without.
2. Could you also declare the *jobs* symmetric? Try it. What must be true
   of the spec for that to be sound, and is it?
3. Add the liveness property "every job is eventually done" with suitable
   fairness, and note what TLC says when you combine it with `SYMMETRY`.

## 4. Constraints (20 min)

1. Remove `CONSTRAINT AttemptsBounded` from the config and run TLC for 30
   seconds. What do you observe? (Stop it with Ctrl-C.)
2. Replace the constraint by a guard in `Claim` (`attempts[j] < 3`). Is
   that the same system? Which would you choose if the real worker pool
   gives up on a job after three attempts? Which if it retries for ever?

## 5. Audit an old spec (45 min)

Pick any spec from modules 05–09 and audit it with this module's habits.
Write down:

1. Two witnesses, and whether they are reachable.
2. One mutation per invariant, and whether the invariant catches it.
3. The smallest model that still shows each bug the spec is about.

`LeaderElection.witness.cfg` is an example of the first.

## Self-check

Finish the sentence three different ways: "TLC said no error, but the spec
was still wrong because..."
