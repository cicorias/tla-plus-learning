# Module 06 — solutions

## 1. Classify

1. Safety — "moving with doors open" is a bad state.
2. Liveness — the complaint is "it never came".
3. Safety — two leaders in one term is a bad state.
4. Safety — a later read that misses the write is a specific bad moment.
5. Liveness.
6. Safety.
7. Safety — a sixth attempt is a bad event. (Bounded "eventually" is safety.)
8. Liveness — "eventual consistency" is the textbook example.

## 2. Formulas

```tla
1. [](~(up /\ draining))
2. [](committed => []committed)
3. request ~> response
4. []<>alarm
5. <>[]idle
```

For 2, an alternative that TLC checks more cheaply is the step property
`[][committed => committed']_vars`: no step un-commits.

## 3. The lossy channel

See [`LossyRetry.tla`](LossyRetry.tla), with two configs.

```sh
mise run tlc solutions/LossyRetry.weak.cfg     # fails
mise run tlc solutions/LossyRetry.cfg          # passes
```

1. Weak fairness on both is not enough. The counterexample is a loop:
   `Send`, `Lose`, `Send`, `Lose`, ... `Deliver` is enabled only while a
   message is in flight. Every `Lose` disables it, so it is never enabled
   *continuously*, and weak fairness makes no promise.

2. ```tla
   StrongSpec == Spec /\ WF_vars(Send) /\ SF_vars(Deliver)
   ```

   `Send` only needs weak fairness: once the message is lost, `Send` stays
   enabled until it is taken. `Deliver` needs strong fairness: it is enabled
   again and again (after each `Send`), so strong fairness forces it to
   happen eventually.

3. "If we keep sending, the network does not lose *every single* copy."
   Reasonable for a working network with random loss. False for an unplugged
   cable — and no protocol can deliver over an unplugged cable, so no honest
   spec should prove that it does. The fairness condition marks exactly
   where the proof depends on the environment.

4. Fairness on `Lose` would *require* the network to lose messages. Faults
   are things that may happen, never things that must.

## 4. The counter

1. A lasso of stuttering: some process has not finished and nobody takes
   another step. Without fairness the scheduler may stop scheduling.
2. With `fair process`, `Termination` holds.
3. It holds with three processes too. Weak fairness is enough *here* because
   each process acquires the lock exactly once: a waiting process's
   `Acquire` step can be disabled only a bounded number of times (once per
   other process), after which it is enabled continuously and weak fairness
   applies. In `Semaphore.tla` the processes loop, so a waiter can be
   overtaken infinitely often — that is what makes strong fairness
   necessary there.

   The lesson: whether weak fairness suffices depends on whether an action
   can be *repeatedly* disabled for ever, which is a property of the whole
   system, not of the action.
