# Module 03 quiz — Actions and invariants

### Q1. In `Withdraw == balance >= 10 /\ balance' = balance - 10`, what is `balance >= 10`?
- A. An invariant
- B. The guard (enabling condition)
- C. The effect
- D. A type check

<details><summary>Answer</summary>

**B** - It contains no primed variable, so it restricts the states in which the action can happen. The primed conjunct is the effect.

</details>

### Q2. A spec has variables x and y. An action is written `x' = x + 1` and nothing else. What does that say about y?
- A. y stays the same
- B. y becomes 0
- C. y is deleted
- D. y may take any value at all in the next state

<details><summary>Answer</summary>

**D** - A formula that does not mention y' does not constrain it. TLC reports that the successor state is not completely specified. Write `UNCHANGED y`.

</details>

### Q3. What does `[][Next]_vars` say?
- A. Eventually a Next step happens
- B. Next is true in every state
- C. Every step is a Next step or leaves vars unchanged
- D. vars never change

<details><summary>Answer</summary>

**C** - `[]` is "always", and `[Next]_vars` is "Next or a stuttering step". It permits steps but never demands them.

</details>

### Q4. TLC reports "Deadlock reached". What has it found?
- A. A reachable state in which no action is enabled
- B. Two processes waiting for each other's locks
- C. An invariant that is false
- D. An infinite loop

<details><summary>Answer</summary>

**A** - Deadlock in TLC means "no successor state". Two processes blocking each other is one way to get there; a countdown reaching zero is another.

</details>

### Q5. You want to know whether your protocol can ever reach a state where `leader /= None`. What is the standard technique?
- A. Add `leader /= None` as an invariant and expect it to pass
- B. Add `leader /= None` to Init
- C. Add `leader = None` as an invariant and expect TLC to find a violation
- D. Read the spec very carefully

<details><summary>Answer</summary>

**C** - Assert the negation. A violation trace is a witness that the state is reachable; "no error" means it is not.

</details>

### Q6. Why do TLA+ specs allow stuttering steps?
- A. To make model checking faster
- B. So that a spec does not claim the world must act, and so that detailed specs can implement abstract ones
- C. Because TLC cannot detect them
- D. They are a historical accident

<details><summary>Answer</summary>

**B** - No spec can force progress, and stuttering lets many low-level steps map onto "nothing visible happened" at a higher level (refinement, module 08).

</details>

### Q7. `Next == (MoveA \/ MoveB) /\ Safe'`. What does the primed `Safe'` do?
- A. Only allows steps whose resulting state satisfies Safe
- B. Makes Safe an invariant that TLC reports on
- C. Checks Safe in the current state
- D. Nothing; operators cannot be primed

<details><summary>Answer</summary>

**A** - Priming a formula evaluates it in the next state. Steps into unsafe states are simply not part of Next.

</details>
