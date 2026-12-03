# Module 13 — solutions

## 1. Durable execution

1. `FinishedMeansRefunded` fails: log, crash, restart, the log says done,
   the step is skipped. "Your refund has been processed" — and no money
   ever arrives. (`AtMostOneRefund` holds: this is the at-most-once side.)
2. `AtMostOneRefund` fails exactly as with no key at all. The coding
   mistake is `key = uuid4()` or `key = now()` *inside* the retried step:
   every attempt gets a different key, so the tool sees unrelated requests.
   The key must be computed from durable inputs, e.g.
   `hash(workflow_id, step_number)`.
3. Sketch:

   ```tla
   VARIABLES phase, logged, refunds, emails, keySeen, crashes
   \* logged \in [{"refund", "email"} -> BOOLEAN], likewise keySeen

   Call(step) == /\ phase = step /\ ~logged[step] /\ ... effect with dedup ...
   Checkpoint(step) == ...
   Resume == after a crash, phase' = the first step not logged

   EmailOnlyAfterRefund == emails >= 1 => refunds >= 1
   ```

   The ordering property holds because `Call("email")` is only reachable
   after the refund step has been called in this run or logged in an
   earlier one — and "logged" is only ever written after the call.

## 2. Handoffs

1. Yes. With no handoffs allowed the only move is `Complete(owner)`: a
   single agent with no delegation. The property holds trivially, which is
   a reminder that the simplest design that meets the requirement has a lot
   going for it.
2. `WF_vars(HumanCompletes)`: "a task in the human queue is eventually
   handled". That is an assumption about an organisation, and it is
   defensible if there is a staffed queue with an SLA and an alert when it
   is breached. It is the kind of assumption you can write into a runbook —
   which is the test of a good fairness condition.
3. - `Handoff.cfg` assumes the system keeps moving; concludes the task
     completes **because the harness caps handoffs**.
   - `Handoff.nolimit.cfg` assumes the same; concludes the task may never
     complete.
   - `Handoff.wishful.cfg` assumes every agent eventually chooses to do the
     work; concludes the task completes. Circular.

   The first two belong in a design review, side by side. The third
   belongs in this course as a warning.

## 3. Shared workspace

1. Two agents read the empty file; each writes "the empty file plus my
   edit"; the second write overwrites the first. Read-modify-write on
   shared state with a gap between read and write: `LostUpdate`, with a
   file for a counter.
2. [`SharedWorkspace.tla`](SharedWorkspace.tla):

   ```tla
   Write(a) ==
       /\ pc[a] = "write"
       /\ version = readVersion[a]
       /\ file' = snapshot[a] \cup {a}
       /\ version' = version + 1
       /\ pc' = [pc EXCEPT ![a] = "done"]
       /\ UNCHANGED <<snapshot, readVersion>>

   Conflict(a) ==
       /\ pc[a] = "write"
       /\ version /= readVersion[a]
       /\ pc' = [pc EXCEPT ![a] = "read"]
       /\ UNCHANGED <<file, version, snapshot, readVersion>>
   ```

3. `\A a \in Agents : WF_vars(Step(a))` — every agent that can take a step
   eventually does. This is fairness of scheduling, not of choice: at each
   point an agent has exactly one enabled step (read, write or conflict),
   so there is no decision to be wished about. Defensible.
4. Each failed write is caused by another agent's *successful* write, and
   each agent writes successfully once. With n agents an agent can be
   beaten at most n − 1 times. If agents kept producing new edits, one slow
   agent could lose the race for ever (starvation; weak fairness would not
   save it, since its `Write` is repeatedly disabled — module 06). Real
   systems add a retry cap followed by escalation, back-off with jitter, or
   a queue.
5. A conditional write: compare-and-swap, `If-Match` with an ETag, a
   database `UPDATE ... WHERE version = ?`. If the check and the write are
   separate actions, another agent can write in between and `NoLostEdits`
   fails again — check-then-act, for the fourth time in this course.

## 4. Fairness audit

1. **Defensible** with a harness timeout: a tool call returns or the
   harness gives up and reports a failure. Model the timeout as an action
   and put the fairness on "returns or times out".
2. **Not defensible.** It assumes a model's choice. Replace with a guard:
   the harness stops offering the expensive tool once a budget is spent.
3. **Defensible conditionally** — given a staffed queue and an SLA. Write
   the SLA down next to the fairness condition.
4. **Not defensible** if "accepts" is the model's decision. Replace with a
   rule that makes acceptance automatic after k refusals, or route to a
   default owner.
