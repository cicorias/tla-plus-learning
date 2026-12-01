# Module 01 quiz — States and behaviours

### Q1. In TLA+, what is a "state"?
- A. A line of the specification
- B. An assignment of a value to every variable
- C. A step taken by the system
- D. The output of the model checker

<details><summary>Answer</summary>

**B** - A state gives each declared variable a value: a snapshot of the whole system.

</details>

### Q2. What does `light' = "green"` mean?
- A. Assign "green" to light
- B. light is currently green
- C. In the next state, light equals "green"
- D. light will eventually be green

<details><summary>Answer</summary>

**C** - The prime refers to the next state. It is a statement that is true or false of a pair of states, not an instruction.

</details>

### Q3. What is the difference between `=` and `==`?
- A. None; they are interchangeable
- B. `=` is equality; `==` introduces a definition
- C. `=` is assignment; `==` is comparison
- D. `==` is used only in config files

<details><summary>Answer</summary>

**B** - `Init == light = "red"` defines Init to be the formula "light equals red". This is the opposite of most programming languages.

</details>

### Q4. An invariant is a property that...
- A. is true in the initial state
- B. is true in every reachable state
- C. is true in at least one reachable state
- D. eventually becomes true

<details><summary>Answer</summary>

**B** - "Every reachable state". C describes reachability (module 10 calls it a witness) and D is liveness (module 06).

</details>

### Q5. TLC prints an error trace of 7 states. What do you know about it?
- A. It is one of the longest possible paths to the error
- B. It is a behaviour allowed by the spec, and no shorter path reaches a violation
- C. It may contain steps the spec does not allow
- D. It always ends in the initial state

<details><summary>Answer</summary>

**B** - Every step in a trace satisfies Next, and breadth-first search finds a shortest route to an invariant violation.

</details>

### Q6. A spec's `Init` is `x = 1 /\ x = 2`. What happens?
- A. x starts as 2, because the last value wins
- B. x starts as either 1 or 2
- C. No state satisfies Init, so there are no behaviours
- D. TLC reports a syntax error

<details><summary>Answer</summary>

**C** - Init is a formula; no value of x makes it true. "Last value wins" is assignment thinking. (`x = 1 \/ x = 2` would give two initial states.)

</details>
