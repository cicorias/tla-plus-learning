# Module 12 quiz — Guardrails

### Q1. A harness records "the user approved the tool `delete`" after the user approved `delete(tmp)`. What can go wrong?
- A. Nothing, the user approved deletion
- B. The tool can no longer be called
- C. A later `delete(prod)` runs without anyone having reviewed it
- D. The approval expires immediately

<details><summary>Answer</summary>

**C** - The approval was for specific content. Recording it at tool granularity lets different, unreviewed arguments through.

</details>

### Q2. Why is the approval property stated as "every executed sensitive call is in `reviewed`" instead of using the harness's own `HasApproval`?
- A. A property phrased in terms of the mechanism cannot reveal that the mechanism is wrong
- B. `HasApproval` is slower to evaluate
- C. TLC does not allow operators in invariants
- D. There is no difference

<details><summary>Answer</summary>

**A** - Properties should refer to ground truth (what a human actually saw). The mechanism is the thing being tested.

</details>

### Q3. Which three capabilities together make data exfiltration by prompt injection possible?
- A. Large context, tool use and streaming
- B. Access to private data, exposure to untrusted content, and a way to send data out
- C. Web browsing, code execution and memory
- D. Multiple agents, retries and timeouts

<details><summary>Answer</summary>

**B** - The "lethal trifecta". Removing any one of the three breaks the attack regardless of the model's behaviour.

</details>

### Q4. In PromptInjection.tla, what is the difference between `tainted` and `hijacked`?
- A. They are synonyms
- B. `hijacked` is set by the harness, `tainted` by the model
- C. `tainted` is about tools, `hijacked` about users
- D. `tainted` is the harness's observable label; `hijacked` is the unobservable truth about the model

<details><summary>Answer</summary>

**D** - Policies can only use `tainted`. The spec keeps `hijacked` so that properties can refer to what is really the case.

</details>

### Q5. What does the invariant `hijacked => tainted` express?
- A. The label over-approximates reality: whenever the model may be compromised, the harness knows the context is suspect
- B. Every tainted context is hijacked
- C. Taint can be cleared safely
- D. The model is never hijacked

<details><summary>Answer</summary>

**A** - Soundness of the label. A guardrail written in terms of `tainted` protects only while this holds.

</details>

### Q6. The harness clears the taint flag after summarising the conversation. Why is that unsound?
- A. Summaries are always longer than the original
- B. Summaries cannot contain private data
- C. Injected instructions can survive in a summary while the label is dropped
- D. It is sound

<details><summary>Answer</summary>

**C** - Content derived from tainted content must stay tainted. Clearing the label on model-produced text breaks `hijacked => tainted`.

</details>

### Q7. A proposed guardrail: "block external sends whenever the model has been hijacked". What is wrong with it?
- A. It is too permissive
- B. It depends on state the harness cannot observe, so it cannot be implemented
- C. It blocks too much
- D. Nothing

<details><summary>Answer</summary>

**B** - Guards must be functions of observable state. This is why taint tracking, an observable over-approximation, is used instead.

</details>

### Q8. A second LLM reviews each outbound message for private data and blocks it if found. In this course's terms that is...
- A. A sound guardrail
- B. A refinement
- C. An invariant
- D. A probabilistic mitigation: an assumption about a model, not a guard enforced by code

<details><summary>Answer</summary>

**D** - The reviewer reads attacker-influenced text and may itself be manipulated or simply wrong. It may be worth having; it cannot be what a proof rests on.

</details>

### Q9. A per-call approval is used to execute the same call twice. Which earlier bug does this most resemble?
- A. Deadlock in MutexRaiseFirst
- B. The duplicate charge from a retried request without deduplication
- C. State explosion
- D. The vacuous invariant in JobQueue

<details><summary>Answer</summary>

**B** - One authorisation, two effects. The remedy has the same shape too: make the token single-use.

</details>
