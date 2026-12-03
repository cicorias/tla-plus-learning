# Module 08 homework

## 1. Find the bug from the trace (30 min)

Without comparing the files, run:

```sh
mise run tlc TwoPhaseBuggy.cfg
```

1. Narrate the trace in plain English.
2. Which action took a step it should not have? Which guard is wrong?
3. Now run `TwoPhaseBuggy.refine.cfg`. At which state does this trace stop,
   compared with the first? Why is that useful when debugging a large spec?

## 2. Mutate the protocol (45 min)

For each change to a copy of `TwoPhase.tla`, **predict** which checks fail
(`Consistent`, `ImplementsTCommit`, `EventuallyAllDecided`, or none), then
run TLC.

1. Delete the `RMChooseToAbort` action.
2. Let an RM abort unilaterally when it is `prepared` as well as `working`.
3. Remove the guard `tmState = "init"` from `TMAbort`.
4. Remove `TMAbort` altogether.
5. In `RMRcvCommitMsg`, add the guard `rmState[r] = "prepared"`.

One of these changes makes nothing fail, although the protocol has lost a
capability. Which, and what check would you add to notice?

## 3. Count the states (15 min)

Run `TwoPhase.cfg` with 2, 3 and 4 resource managers and record the number
of distinct states. Roughly what is the growth factor per RM? What does
that suggest about checking with 10?

## 4. Recovery (60 min, stretch)

In a copy of `TwoPhaseCrash.tla`, add an action `TMRecover` that brings a
crashed TM back.

1. First version: the TM recovers into `"init"` with `tmPrepared` intact
   (it kept everything on disk). Does `EventuallyAllDecided` hold, given
   suitable fairness on `TMRecover`?
2. Second version: the TM recovers with `tmPrepared = {}` (it lost its
   memory of votes). RMs do not re-send `Prepared`... or do they? Look at
   how the network is modelled. Does liveness hold? Why?
3. What does version 2 tell you about how the *network model* can mask a
   real-world problem?

## Self-check

Explain refinement to a colleague in two sentences, without using the word
"refinement".
