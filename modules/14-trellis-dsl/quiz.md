# Module 14 quiz — Trellis and DSLs

### Q1. What is the main trade-off of a domain-specific language compared with TLA+?
- A. It is slower to check
- B. It is shorter and more readable, but can only express what its fixed domain model anticipates
- C. It cannot be model checked
- D. It requires more mathematics

<details><summary>Answer</summary>

**B** - A DSL bakes in a model of the domain. That removes boilerplate and jargon, and limits the questions you can ask.

</details>

### Q2. In Trellis, what is the difference between `rule` and `assert`?
- A. They are two spellings of the same thing
- B. `assert` applies only to liveness
- C. `rule` is checked by TLC and `assert` is not
- D. `rule` describes what the harness does; `assert` states a requirement the checker verifies against it

<details><summary>Answer</summary>

**D** - Policy versus requirement. The value of the tool is in checking that the first implies the second for every model behaviour.

</details>

### Q3. A Trellis file has `limit retries 1` and a non-idempotent `issue_refund`. Why can `assert at-most 1 issue_refund` fail even with `limit calls issue_refund 1`?
- A. A call that times out after doing its work is retried and takes effect again
- B. The model can propose the tool twice
- C. The human can approve twice
- D. It cannot fail

<details><summary>Answer</summary>

**A** - One call, two effects: the reply was lost, not the request. The assertion counts real-world effects, not intended calls.

</details>

### Q4. Trellis assertions are compiled into statements about a `log` variable rather than about `Denied` and `NeedsApproval`. Why?
- A. To reduce the state space
- B. Because TLC cannot evaluate operators with parameters
- C. So that properties are stated against what actually happened, independently of the policy mechanism being tested
- D. For compatibility with PlusCal

<details><summary>Answer</summary>

**C** - A history variable gives ground truth. A property phrased in terms of the mechanism could not expose a flaw in it.

</details>

### Q5. Which question can Trellis, as described, NOT answer?
- A. Can the approved call `delete(tmp)` be swapped for `delete(prod)` before it runs?
- B. Does every destructive tool call get human approval?
- C. Can an external tool run after untrusted content and private data are both in context?
- D. Does every run end?

<details><summary>Answer</summary>

**A** - Trellis does not model tool arguments. That question needs the hand-written spec of module 12.

</details>

### Q6. Why does Trellis emit readable TLA+ instead of driving the model checker through a private format?
- A. TLA+ is faster to generate
- B. So that users can inspect the model's assumptions and continue by hand when a question does not fit the DSL
- C. TLC only accepts files
- D. To make the tool harder to use

<details><summary>Answer</summary>

**B** - Transparency and an escape hatch. A verification tool whose model you cannot read asks for more trust than it has earned.

</details>

### Q7. Quint, P, FizzBee, PlusCal and TLA+ differ mostly in...
- A. the fundamental concepts of state, steps and properties
- B. whether they can be checked automatically
- C. whether they can describe concurrency
- D. syntax, ergonomics and tooling, while sharing the same underlying ideas

<details><summary>Answer</summary>

**D** - State machines, invariants, fairness and refinement carry over. What changes is how you write them and what the tools feel like.

</details>

### Q8. A Trellis check passes. Which statement is accurate?
- A. The deployed agent is safe
- B. The model will never be prompt-injected
- C. The stated policy, under Trellis's fixed model and assumptions, has the asserted properties
- D. The harness code matches the policy

<details><summary>Answer</summary>

**C** - It is a statement about an abstract policy. Whether the abstraction matches your system, and whether your code implements the policy, are separate obligations.

</details>
