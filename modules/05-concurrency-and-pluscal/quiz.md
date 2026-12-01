# Module 05 quiz — Concurrency and PlusCal

### Q1. What is the "interleaving" model of concurrency?
- A. All processes take a step at the same instant
- B. A behaviour is one sequence of steps, each taken by a single process, in any order
- C. Processes run strictly one after another to completion
- D. Each process has its own separate state space

<details><summary>Answer</summary>

**B** - Concurrency is modelled as every possible ordering of individual steps. Next says "some process takes a step".

</details>

### Q2. In PlusCal, what determines which statements form one atomic step?
- A. Each statement is its own step
- B. Each line is one step
- C. Everything between one label and the next is one step
- D. The translator decides

<details><summary>Answer</summary>

**C** - Labels are the atomicity boundaries. Adding or removing a label changes what can be interrupted.

</details>

### Q3. Two processes run `Read: tmp := x; Write: x := tmp + 1;` once each, starting from x = 0. Which final values of x are possible?
- A. Only 2
- B. 1 or 2
- C. 0, 1 or 2
- D. Only 1

<details><summary>Answer</summary>

**B** - If one process finishes before the other reads, x = 2. If both read 0 before either writes, x = 1. x = 0 is impossible because at least one write of tmp + 1 >= 1 happens last.

</details>

### Q4. What does `await ~locked;` do?
- A. Pauses the process for a fixed time
- B. Makes the step containing it enabled only when `locked` is false
- C. Sets locked to FALSE
- D. Throws an error if the lock is held

<details><summary>Answer</summary>

**B** - `await` becomes a guard in the generated action. There is no time in the model; the step simply cannot happen until the condition holds.

</details>

### Q5. A colleague removes a label from a PlusCal algorithm and the invariant now passes. What should you conclude?
- A. The bug is fixed
- B. The model now claims two operations are indivisible; that must be justified by the real system
- C. TLC has a bug
- D. Labels never affect correctness

<details><summary>Answer</summary>

**B** - Coarser atomicity removes interleavings from the model. If the real system can be interrupted there, the model is now hiding the bug rather than fixing it.

</details>

### Q6. You edit a PlusCal algorithm and run TLC without re-translating. What does TLC check?
- A. The new algorithm
- B. The old algorithm, because TLC reads the generated TLA+
- C. Both
- D. Nothing; TLC refuses to run

<details><summary>Answer</summary>

**B** - TLC ignores the PlusCal comment entirely and checks the TLA+ between BEGIN TRANSLATION and END TRANSLATION.

</details>

### Q7. "Raise your own flag, then wait for the other's flag to be down" gives mutual exclusion but can deadlock. Which statement is right?
- A. A deadlock violates the MutualExclusion invariant
- B. A stuck system satisfies every invariant, so invariants alone cannot express "it makes progress"
- C. Deadlock is impossible if mutual exclusion holds
- D. TLC cannot detect this

<details><summary>Answer</summary>

**B** - Invariants say nothing bad is ever true of a state. Being stuck is not a bad state; it is the absence of future steps. TLC's deadlock check catches this case, and liveness properties (module 06) express progress in general.

</details>
