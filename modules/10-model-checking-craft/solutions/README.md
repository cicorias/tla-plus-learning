# Module 10 — solutions

## 1. Repairing the job queue

1. With 3 workers and 3 jobs the witness is violated: every job *can*
   finish, because each worker only ever needs to do one. The bug — a
   worker never becoming free again — only shows when there are more jobs
   than workers. A test with a generous worker pool passes; production with
   a backlog stalls.
2. `status[j] = "complete"` should be `"done"`. With that fixed,
   `DoneJobsReleased` fails after two steps: a worker claims a job and
   finishes it, and the finished job still has an owner.
3. `Finish` must release the worker:

   ```tla
   Finish(w, j) ==
       /\ status[j] = "running"
       /\ owner[j] = w
       /\ status' = [status EXCEPT ![j] = "done"]
       /\ owner' = [owner EXCEPT ![j] = NoOwner]
       /\ UNCHANGED attempts
   ```

   See [`JobQueue.tla`](JobQueue.tla), and run:

   ```sh
   mise run tlc solutions/JobQueue.cfg            # pass
   mise run tlc solutions/JobQueue.witness.cfg    # violated: the queue drains
   ```

4. For example `NeverRetried == \A j \in Jobs : attempts[j] <= 1`, expected
   to be violated by claim, crash, claim.

## 2. Mutations

1. `OneJobPerWorker` fails: a worker claims two jobs. Caught.
2. **Nothing notices.** The crashed worker's job goes back to `queued` but
   still names the worker as owner, so that worker is "busy" for ever — the
   original bug, now triggered only by a crash. Every invariant passes, and
   the witness `NeverAllDone` is still violated, because behaviours with no
   crash drain the queue perfectly well. The missing check is a sanity
   invariant about what a sensible state looks like:

   ```tla
   QueuedHasNoOwner == \A j \in Jobs : status[j] = "queued" => owner[j] = NoOwner
   ```

   which fails one step after the first crash.
3. **Nothing notices**, and here nothing should: `Finish(w, j)` is
   quantified over all workers, so without the guard *any* worker can
   finish any running job — and the resulting states are exactly those the
   right worker would have produced. The spec does not record *who*
   finished a job. If that matters ("only the owner may report
   completion"), add a history variable and an invariant. A mutation that
   nothing catches is a prompt to ask whether a property is missing.
4. No invariant fails — nothing ever happens. TLC reports **1 distinct
   state**, and the witness passes, which is the alarm.

The moral: witnesses catch "the system can do nothing"; they do not catch
"the system degrades after a fault", because the fault-free behaviours
still exist. Sanity invariants over the data ("a queued job has no owner")
cover that gap, and cost one line each.

## 3. Symmetry

1. See [`JobQueue.sym.cfg`](JobQueue.sym.cfg): 545 distinct states without
   symmetry, 335 with.
2. Yes: the spec never distinguishes one job from another, so
   `Permutations(Jobs)` is sound too, and the two symmetry sets can be
   combined with `\cup`. Soundness requires that nothing in the spec or the
   *properties* names a particular job or orders them.
3. TLC prints a warning that symmetry reduction with liveness checking can
   miss violations. Drop `SYMMETRY` for liveness runs.

## 4. Constraints

1. The state count climbs without stopping: `attempts` is unbounded, so the
   state space is infinite.
2. Not the same system. The guard models a pool that **abandons** a job
   after three attempts — the job can then be stuck in `queued` for ever,
   which is a design decision with consequences (a liveness property would
   show them). The constraint models a pool that retries for ever, of which
   TLC inspects only the first few rounds. Model what the real system does;
   use a constraint when the real system is unbounded.

## 5. Audit

Answers vary. A sample, for `TwoPhase.tla`:

- Witnesses: "some RM commits" and "some RM aborts after another prepared"
  — both reachable.
- Mutation for `Consistent`: let a prepared RM abort unilaterally — caught.
- Smallest model: 2 RMs suffice for every scenario in module 08, including
  blocking.
