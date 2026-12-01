# Module 07 quiz — Messages and failures

### Q1. A spec models the network as `msgs`, a set to which messages are added and from which they are never removed. Which faults does this model include?
- A. None; delivery is perfect
- B. Loss, duplication and reordering
- C. Loss only
- D. Duplication only

<details><summary>Answer</summary>

**B** - A message may never be received (loss), may be received repeatedly because it stays in the set (duplication), and any message may be received at any time (reordering).

</details>

### Q2. How is a timeout usually modelled in TLA+?
- A. As an action that may occur at any time while the process is waiting
- B. With a clock variable that counts milliseconds
- C. It cannot be modelled
- D. With strong fairness

<details><summary>Answer</summary>

**A** - Leaving time out makes the spec valid for every timeout value and every delay, including a timeout that fires just before the reply arrives.

</details>

### Q3. A client sends a request and hears nothing. What can it conclude?
- A. The request was lost
- B. The server crashed
- C. The request was processed but the reply was lost
- D. Nothing: all of these look the same from the client

<details><summary>Answer</summary>

**D** - Silence is ambiguous. This is why a retry risks duplicating the effect and not retrying risks losing it.

</details>

### Q4. Which operation is idempotent?
- A. Set the status of order 17 to "shipped"
- B. Increment a counter
- C. Append "x" to a log
- D. Send an email

<details><summary>Answer</summary>

**A** - Applying it twice leaves the same state as applying it once. The others accumulate an effect per application.

</details>

### Q5. A system retries requests until acknowledged, and the receiver deduplicates by request id. What does it provide?
- A. At-most-once delivery
- B. At-least-once delivery with exactly-once effect
- C. Exactly-once delivery
- D. No guarantee

<details><summary>Answer</summary>

**B** - Messages may arrive several times (at-least-once); deduplication ensures the effect happens once. The network itself never delivers "exactly once".

</details>

### Q6. Should the action `LoseMessage` have a fairness condition?
- A. Yes - otherwise messages are never lost
- B. Yes - strong fairness, so that loss is realistic
- C. No - a fault may occur but must never be required to occur
- D. It makes no difference

<details><summary>Answer</summary>

**C** - Without fairness the action is still allowed, so every behaviour with loss is explored. Fairness would exclude the behaviours in which the network happens to work.

</details>

### Q7. In a crash action, which variables should be reset?
- A. All of them
- B. None of them
- C. Those representing memory; those representing durable storage are left unchanged
- D. Only the network

<details><summary>Answer</summary>

**C** - Modelling a crash means deciding which state is volatile and which survives. Getting that boundary wrong, in the design or in the spec, is a classic source of bugs.

</details>

### Q8. Why check an invariant like `NeverConfirmed` that you expect to FAIL?
- A. To slow TLC down
- B. To test the network model
- C. Because TLC requires at least one failing invariant
- D. As a witness that the interesting state is reachable, so that passing safety checks are not hollow

<details><summary>Answer</summary>

**D** - If confirmation were unreachable, safety properties about confirmed payments would hold vacuously. A violated "never" invariant demonstrates reachability.

</details>
