# Module 11 quiz — LLM systems as state machines

### Q1. In this course, how is the LLM modelled?
- A. As a function from prompt to the most likely answer
- B. As a component that may choose any action its interface allows, at any time
- C. As a set of weights
- D. As a random number generator with a fixed seed

<details><summary>Answer</summary>

**B** - Nondeterministic choice over the whole interface. No attempt is made to predict the model, so results hold for any model.

</details>

### Q2. A property is verified with the model treated as unconstrained. Which statement follows?
- A. The property depends on the system prompt
- B. The property is enforced by the harness, independently of what the model does
- C. The property holds only for the model version tested
- D. The property is about answer quality

<details><summary>Answer</summary>

**B** - If it holds for every possible model behaviour, the model cannot be what makes it true. Deterministic code around the model is.

</details>

### Q3. Which property can this approach NOT establish?
- A. The agent never runs a tool outside the allowlist
- B. The agent always stops within the step budget
- C. The agent never spends more than the cost limit
- D. The agent's final answer is correct

<details><summary>Answer</summary>

**D** - Correctness of content depends on the model's output, which is deliberately left arbitrary. A, B and C are envelope properties enforceable by the harness.

</details>

### Q4. Why does AgentLoop let the model request tools from `Tools` rather than only from `Allowed`?
- A. To make the state space larger
- B. Because a real model can emit any tool name, and restricting the model in the spec would make the allowlist property hold trivially
- C. It is a mistake in the spec
- D. Because TLC requires it

<details><summary>Answer</summary>

**B** - Narrowing the model's choices in the spec is a hidden assumption about model behaviour. The harness's check must be what makes the property true.

</details>

### Q5. With no step budget, `Terminates` fails. What does the counterexample show?
- A. A deadlock
- B. A crash in the harness
- C. A loop in which every component works and the model never chooses to finish
- D. An invariant violation

<details><summary>Answer</summary>

**C** - It is a liveness failure with a lasso-shaped trace: nothing is stuck, the loop simply never ends.

</details>

### Q6. What does `WF_vars(Next)` assume in AgentLoop?
- A. The model eventually finishes the task
- B. The system does not hang: some enabled step is eventually taken
- C. Every tool is eventually called
- D. The model never requests a disallowed tool

<details><summary>Answer</summary>

**B** - It is fairness on the system as a whole. It does not prefer any particular step, so it cannot force the model to finish.

</details>

### Q7. A team's safeguard against deleting production data is a system-prompt instruction. In this module's terms, that is...
- A. A harness-enforced guarantee
- B. An invariant
- C. An assumption about model behaviour, not a property of the system
- D. A fairness condition

<details><summary>Answer</summary>

**C** - It influences what the model is likely to do. Nothing prevents the action if the model emits it anyway. A guarantee requires a guard in code.

</details>

### Q8. A step budget is counted when a tool executes, not when the model requests one. What goes wrong?
- A. Nothing
- B. The allowlist stops working
- C. The model can make unlimited rejected requests, so the loop may never end
- D. The budget is exceeded by one

<details><summary>Answer</summary>

**C** - Rejected requests cost a model turn but are never counted. Bound the resource that is actually consumed on every iteration.

</details>
