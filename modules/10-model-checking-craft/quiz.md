# Module 10 quiz — Model-checking craft

### Q1. What is a "witness" check?
- A. An invariant you expect to hold in all states
- B. A proof written by hand
- C. A deliberately false "never" claim, checked so that TLC's counterexample demonstrates a state is reachable
- D. A second model checker run for comparison

<details><summary>Answer</summary>

**C** - Asserting that something cannot happen and seeing TLC refute it proves it can. If TLC does not refute it, your model cannot do the thing at all.

</details>

### Q2. An invariant `status = "complete" => owner = None` passes, but the spec only ever sets status to "done". The invariant is...
- A. vacuously true, and would pass for any spec
- B. correct and useful
- C. a liveness property
- D. a type error TLC should have caught

<details><summary>Answer</summary>

**A** - The antecedent is never true. TLA+ is untyped and strings are plain values, so nothing flags the mismatch.

</details>

### Q3. Adding one more server multiplies the number of states by 19. This is called...
- A. Stuttering
- B. Refinement
- C. Symmetry
- D. State explosion

<details><summary>Answer</summary>

**D** - State counts grow multiplicatively with each added component, which is the central practical limit of explicit-state model checking.

</details>

### Q4. When is symmetry reduction sound?
- A. Always
- B. When the spec and properties treat the elements of the symmetric set interchangeably
- C. Only for sets of numbers
- D. Only when checking liveness

<details><summary>Answer</summary>

**B** - If any element is singled out (by CHOOSE, by ordering, by name in a property), permuted states are not equivalent. And it should not be used with liveness checking at all.

</details>

### Q5. What does `CONSTRAINT AttemptsBounded` do?
- A. Adds a guard to every action
- B. Reports an error when the constraint is violated
- C. Removes the variable from the state
- D. Makes TLC stop exploring beyond states that violate the constraint

<details><summary>Answer</summary>

**D** - It bounds the search, not the spec. No error is reported; states beyond the bound are simply not expanded.

</details>

### Q6. TLC's simulation mode runs 100,000 random behaviours and finds no violation. What can you conclude?
- A. No violation was found among the sampled behaviours; others are untested
- B. The property holds for all sizes
- C. The property holds for the model
- D. The spec has no reachable states

<details><summary>Answer</summary>

**A** - Simulation is sampling. It is good at finding bugs and cannot establish their absence.

</details>

### Q7. Which is the best first response to a model that is too large to check?
- A. Buy a bigger machine
- B. Remove invariants
- C. Shrink the constants and abstract away detail that cannot affect the property
- D. Switch to simulation only

<details><summary>Answer</summary>

**C** - Most design bugs appear in very small configurations, and abstraction removes whole dimensions of state. Hardware and sampling come after.

</details>

### Q8. After removing an action from Next by mistake, which signal is most likely to alert you?
- A. A violated invariant
- B. A suspiciously small state count, or a witness that is no longer violated
- C. A syntax error
- D. A deadlock in every case

<details><summary>Answer</summary>

**B** - Fewer behaviours cannot break safety. The evidence is indirect: fewer states than expected, shallower depth, unreachable witnesses.

</details>

### Q9. TLC verifies your protocol for 3 servers. Which statement is accurate?
- A. The protocol is proven for all cluster sizes
- B. The implementation is correct
- C. The 3-server model of the design satisfies the stated properties
- D. Liveness holds under all schedulers

<details><summary>Answer</summary>

**C** - The claim is about a finite model of a design under stated assumptions. That is strong evidence and a precise statement - no more, no less.

</details>
