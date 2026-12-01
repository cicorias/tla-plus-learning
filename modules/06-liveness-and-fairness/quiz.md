# Module 06 quiz — Liveness and fairness

### Q1. Which is a liveness property?
- A. Every submitted job eventually completes
- B. No two processes are in the critical section together
- C. The balance is never negative
- D. A message is delivered at most once

<details><summary>Answer</summary>

**A** - It can only be violated by an infinite behaviour in which the job never completes. The others are violated at a specific bad moment, which makes them safety properties.

</details>

### Q2. `Spec == Init /\ [][Next]_vars` and the property `<>done`. TLC reports a violation ending in "Stuttering". Why?
- A. The spec has a deadlock
- B. TLC does not support `<>`
- C. The property is written incorrectly
- D. Without fairness, a behaviour may stop taking Next steps for ever

<details><summary>Answer</summary>

**D** - `[][Next]_vars` permits stuttering for ever, and in such a behaviour `done` may never become true. Liveness needs a fairness assumption.

</details>

### Q3. What does `WF_vars(A)` assert?
- A. A happens infinitely often
- B. If A is enabled continuously from some point on, then A eventually happens
- C. If A is enabled infinitely often, then A eventually happens
- D. A is always enabled

<details><summary>Answer</summary>

**B** - Weak fairness needs A to stay enabled. C is strong fairness. Neither says A happens when it is not enabled.

</details>

### Q4. A process waits for a lock that other processes keep taking and releasing. Its acquire action is enabled, disabled, enabled, disabled... for ever. Which fairness makes it eventually acquire the lock?
- A. None is needed
- B. Weak fairness on its acquire action
- C. Strong fairness on its acquire action
- D. Weak fairness on the release actions

<details><summary>Answer</summary>

**C** - The action is repeatedly but not continuously enabled, which is exactly the case where weak fairness is silent and strong fairness applies.

</details>

### Q5. What is the difference between `[]<>P` and `<>[]P`?
- A. `[]<>P`: P keeps recurring. `<>[]P`: eventually P holds for ever
- B. None
- C. `[]<>P`: P holds for ever from some point. `<>[]P`: P keeps recurring
- D. `[]<>P` is safety, `<>[]P` is liveness

<details><summary>Answer</summary>

**A** - "Always eventually" means infinitely often; "eventually always" means it becomes permanently true. A blinking light satisfies the first for "on" but not the second.

</details>

### Q6. Why is a fairness condition called an assumption?
- A. Because TLC assumes it without checking
- B. Because it is optional syntax
- C. Because it restricts attention to behaviours where the environment co-operates; the property is only proved for those
- D. Because it only applies to PlusCal

<details><summary>Answer</summary>

**C** - Fairness removes behaviours from consideration. If the real scheduler or network can behave in a way your fairness condition excludes, the liveness result does not apply to it.

</details>

### Q7. "The request is answered within 3 steps." Safety or liveness?
- A. Liveness, because it is about something eventually happening
- B. Safety, because a violation is visible after a finite number of steps
- C. Neither
- D. Both

<details><summary>Answer</summary>

**B** - With a bound, you can point to the step at which the deadline was missed. Bounded eventuality is a safety property.

</details>

### Q8. Should the action "the network loses a message" be given a fairness condition?
- A. Yes, weak fairness
- B. Yes, strong fairness
- C. Only in PlusCal
- D. No - fairness would oblige the fault to occur

<details><summary>Answer</summary>

**D** - Faults may happen; they are never required to. Fairness belongs on the actions the system or environment is expected to perform eventually.

</details>
