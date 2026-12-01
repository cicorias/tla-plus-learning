# Module 15 quiz — LLM-assisted specification

### Q1. In an LLM-assisted workflow, which decision must stay with the human?
- A. The indentation of the spec
- B. The order of definitions
- C. The names of the variables
- D. What the properties are and which assumptions are acceptable

<details><summary>Answer</summary>

**D** - Properties state intent and assumptions carry risk. A model can propose them, but accepting them is accepting responsibility.

</details>

### Q2. An LLM is told "make TLC pass". Which outcome is the most worrying?
- A. It adds comments
- B. It weakens an invariant or adds a fairness assumption until the check passes
- C. It changes the protocol to fix a real bug
- D. It renames actions

<details><summary>Answer</summary>

**B** - Passing can be reached by changing the design, the property or the assumptions. The last two are easier and silently change what was verified.

</details>

### Q3. A spec's config uses a single client and its mutual-exclusion invariant passes. This is an example of...
- A. A model too small for the property to be violable
- B. A sound verification
- C. A liveness failure
- D. A refinement

<details><summary>Answer</summary>

**A** - With one client no protocol can violate mutual exclusion. Use at least two of everything that can conflict.

</details>

### Q4. In LeaseLockDraft, the `Expire` action has the guard `holder \notin writing`. What is wrong with that?
- A. Nothing; it is a necessary safety check
- B. It causes a deadlock
- C. It makes a fault wait for a convenient moment, removing the dangerous scenario from the model
- D. It is a syntax error

<details><summary>Answer</summary>

**C** - Time does not consult the client. Faults must be able to occur at the worst moment, or the spec is studying a kinder world than the real one.

</details>

### Q5. Which check most directly exposes a vacuous invariant `A => B`?
- A. Running TLC with more workers
- B. Enabling symmetry
- C. Adding fairness
- D. Checking `~A` as an invariant and seeing whether TLC can violate it

<details><summary>Answer</summary>

**D** - If `~A` holds everywhere, `A` is unreachable and the implication can never fail. A violation is a witness that the invariant has teeth.

</details>

### Q6. What do fencing tokens guarantee?
- A. Only one client ever believes it holds the lease
- B. Leases never expire
- C. Storage never accepts a write from an older lease after accepting one from a newer lease
- D. Clients never pause

<details><summary>Answer</summary>

**C** - Stale believers still exist; their writes are rejected at the resource. The check is moved to the one place that sees everything.

</details>

### Q7. Which prompt practice most improves an LLM-drafted spec?
- A. Asking for the longest possible spec
- B. Stating the properties up front as fixed, and asking for assumptions, witnesses and mutations alongside the spec
- C. Asking it to verify the spec itself and report the result
- D. Omitting the requirements so it can be creative

<details><summary>Answer</summary>

**B** - Fixed requirements prevent quiet weakening; explicit assumptions can be reviewed; witnesses and mutations are tests of the spec that you run yourself.

</details>

### Q8. TLC reports no error. Which question has it answered?
- A. Whether this spec satisfies this property under these assumptions, for this model
- B. Whether the property is the right one
- C. Whether the spec describes the real system
- D. Whether the code is correct

<details><summary>Answer</summary>

**A** - Exactly that and nothing more. The other three are human judgements.

</details>

### Q9. The pattern "fluent generator plus strict checker" applies beyond specs. Which pairing fits it?
- A. An LLM writes code; another LLM says it looks fine
- B. An LLM writes a proof; a proof assistant checks it
- C. An LLM writes a summary; the same LLM rates it
- D. An LLM writes a spec; nobody runs TLC

<details><summary>Answer</summary>

**B** - The checker must be something that cannot be persuaded. A second model is a second opinion, not a proof.

</details>
