# Module 13 quiz — Reliable and multi-agent workflows

### Q1. An orchestrator calls a refund tool, then crashes before recording the step as done. On restart it resumes from its log. What happens without further safeguards?
- A. The step is run again and a second refund is issued
- B. The step is skipped
- C. The refund is rolled back
- D. The workflow fails permanently

<details><summary>Answer</summary>

**A** - The log says "not done", so the step re-executes. The effect in the outside world already happened and cannot be undone by the orchestrator.

</details>

### Q2. Reversing the order - record the step as done, then call the tool - gives which failure mode?
- A. Two refunds
- B. A deadlock
- C. No failure mode
- D. A step recorded as done that never actually happened

<details><summary>Answer</summary>

**D** - A crash between the two leaves the log ahead of reality: at-most-once instead of at-least-once. Neither ordering is exactly-once.

</details>

### Q3. Where should an idempotency key for a workflow step come from?
- A. A random UUID generated when the step runs
- B. Durable facts such as the workflow id and step number
- C. The current timestamp
- D. The model's output text

<details><summary>Answer</summary>

**B** - The key must be identical on every attempt at the same logical step. Anything generated afresh on each attempt, or derived from text the model may regenerate differently, defeats deduplication.

</details>

### Q4. Agents hand a task back and forth for ever. Every step is legal and no component is blocked. This is...
- A. A deadlock
- B. A safety violation
- C. A livelock
- D. A refinement failure

<details><summary>Answer</summary>

**C** - Busy without progress. It violates only a liveness property, so invariants and the deadlock check both miss it.

</details>

### Q5. Why does a handoff budget make `EventuallyDone` hold under plain weak fairness?
- A. Because the model becomes more likely to finish
- B. It does not
- C. Because TLC stops exploring
- D. Because once the budget is spent, completing is the only enabled step, and weak fairness forces an enabled step

<details><summary>Answer</summary>

**D** - The harness removes the alternative. Liveness is engineered by making progress the only remaining move, not by trusting a choice.

</details>

### Q6. A spec adds `SF_vars(Complete(a))` for every agent and the liveness property passes with no handoff limit. What should you conclude?
- A. The design is live
- B. The property passes only because the spec assumes agents eventually choose to do the work - the very thing in doubt
- C. Strong fairness is always appropriate for LLMs
- D. TLC is unsound for strong fairness

<details><summary>Answer</summary>

**B** - The assumption restates the desired conclusion. Fairness may be assumed of infrastructure, never of a model's decisions.

</details>

### Q7. Two agents each read a file, think, and write back their version. The second write discards the first agent's edit. Which earlier spec has the same structure?
- A. TCommit
- B. Paxos
- C. LostUpdate (module 05)
- D. LiveLight

<details><summary>Answer</summary>

**C** - Read-modify-write on shared state with a gap between read and write. With model inference in the gap, the race window is very wide.

</details>

### Q8. In optimistic concurrency, why must "check the version" and "write" be one atomic action?
- A. Otherwise another writer can slip in between, and the stale write goes through
- B. For performance
- C. TLA+ requires it syntactically
- D. They need not be

<details><summary>Answer</summary>

**A** - Separate check and write is check-then-act. Storage must provide a conditional write (compare-and-swap).

</details>

### Q9. Which fairness assumption is defensible for an agent system?
- A. The model eventually picks the correct tool
- B. Agents eventually stop handing off
- C. A tool call eventually returns or the harness's timeout fires
- D. The model eventually says it is finished

<details><summary>Answer</summary>

**C** - It concerns infrastructure, and the harness can enforce it with a timeout. The others are assumptions about what a model will choose.

</details>
