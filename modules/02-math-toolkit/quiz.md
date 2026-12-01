# Module 02 quiz — The maths toolkit

### Q1. When is `A => B` false?
- A. Whenever A is false
- B. Whenever B is false
- C. Only when A is true and B is false
- D. Only when A and B are both false

<details><summary>Answer</summary>

**C** - That is the single falsifying case. If A is false the implication is true regardless of B.

</details>

### Q2. What is `\A x \in {} : x > 5`?
- A. TRUE
- B. FALSE
- C. An error, because the set is empty
- D. It depends on x

<details><summary>Answer</summary>

**A** - A universal statement over the empty set is vacuously true: there is no element that could contradict it.

</details>

### Q3. What is `{x * 2 : x \in {1, 2, 3}} \cap {x \in 1..6 : x > 3}`?
- A. `{2, 4, 6}`
- B. `{4, 6}`
- C. `{4, 5, 6}`
- D. `{}`

<details><summary>Answer</summary>

**B** - The first set is {2, 4, 6} (a map), the second is {4, 5, 6} (a filter); their intersection is {4, 6}.

</details>

### Q4. Which statement about `CHOOSE x \in S : P(x)` is correct?
- A. It picks a random element each time it is evaluated
- B. It makes TLC explore one behaviour per matching element
- C. It denotes one fixed, but unspecified, element satisfying P
- D. It returns the set of all elements satisfying P

<details><summary>Answer</summary>

**C** - CHOOSE is deterministic. To let TLC explore every possibility, use `\E` in an action.

</details>

### Q5. "Every server that is a leader has a log." Which formula says this?
- A. `\A s \in Servers : IsLeader(s) /\ HasLog(s)`
- B. `\A s \in Servers : IsLeader(s) => HasLog(s)`
- C. `\E s \in Servers : IsLeader(s) => HasLog(s)`
- D. `\E s \in Servers : IsLeader(s) /\ HasLog(s)`

<details><summary>Answer</summary>

**B** - "Every X that is Y has Z" is a universal implication. A would require every server to be a leader; D only says some leader has a log.

</details>

### Q6. How many elements does `SUBSET {1, 2, 3}` have?
- A. 3
- B. 6
- C. 8
- D. 9

<details><summary>Answer</summary>

**C** - A set with n elements has 2^n subsets, including the empty set and itself: 2^3 = 8.

</details>

### Q7. An invariant reads `status = "comitted" => balance >= 0`, and the spec only ever uses the string "committed". What will TLC report?
- A. A spelling error
- B. The invariant is violated in the first state
- C. No error, because the invariant is vacuously true
- D. A deadlock

<details><summary>Answer</summary>

**C** - The left-hand side is never true, so the implication is always true and can never fail. Strings are just values; TLC cannot know one is a typo.

</details>
