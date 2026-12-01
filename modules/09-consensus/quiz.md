# Module 09 quiz — Consensus

### Q1. Why do consensus protocols use majority quorums?
- A. A majority is faster to contact than everyone
- B. Any two majorities share at least one member, so conflicting decisions would need one server to contradict itself
- C. Majorities are required by the network layer
- D. To make the protocol fair

<details><summary>Answer</summary>

**B** - Quorum intersection is the basis of every safety argument: the shared member is where the conflict is detected and refused.

</details>

### Q2. A cluster has 7 servers. How many can be down while a leader can still be elected?
- A. 2
- B. 4
- C. 3
- D. 6

<details><summary>Answer</summary>

**C** - A majority of 7 is 4, so up to 3 servers may be unavailable.

</details>

### Q3. What does OneLeaderPerTerm guarantee?
- A. No two different servers are leader in the same term
- B. There is always exactly one leader
- C. There is never more than one leader at any moment
- D. A leader is eventually elected

<details><summary>Answer</summary>

**A** - Leaders of different terms may coexist briefly; the older one is rejected because of its stale term. It is a safety property, so it does not promise that any leader exists.

</details>

### Q4. A server grants a vote, crashes before writing the vote to disk, restarts, and votes for a different candidate in the same term. Which invariant of the protocol has been broken?
- A. Terms only increase
- B. Messages are delivered in order
- C. A leader must have a quorum
- D. Each server votes at most once per term

<details><summary>Answer</summary>

**D** - With that rule gone, two candidates can both collect a majority in one term. The vote must be durable before the reply is sent.

</details>

### Q5. In a config file, what does `Quorums <- HalfQuorums` do?
- A. Asserts the two definitions are equal
- B. Declares a new constant
- C. For this model, replaces the definition Quorums with HalfQuorums
- D. Runs the check twice

<details><summary>Answer</summary>

**C** - Config files can override definitions as well as assign constants, which lets you explore variants without editing the module.

</details>

### Q6. In Paxos phase 2a, a leader has promises from a quorum, and two of them report earlier votes: (ballot 1, "x") and (ballot 3, "y"). What may it propose?
- A. Any value it likes
- B. "x", because it was voted for first
- C. Nothing; the ballot must be abandoned
- D. "y", the value of the highest-numbered reported vote

<details><summary>Answer</summary>

**D** - If any value was already chosen, it is the one carried by the highest earlier ballot visible in a quorum of promises. Proposing it preserves a possible earlier decision.

</details>

### Q7. The specs in this module check safety but not that a leader is eventually elected. Why?
- A. TLC cannot check liveness
- B. Termination of consensus cannot be guaranteed in a fully asynchronous system with failures, so the protocols promise it only under stable conditions
- C. Liveness is unimportant
- D. The authors forgot

<details><summary>Answer</summary>

**B** - This is the FLP impossibility result. Duelling candidates can outbid each other for ever; real systems rely on randomised timeouts and periods of stability.

</details>

### Q8. How does `Paxos.tla` connect to `Consensus.tla`?
- A. It defines `chosen` from its messages and checks that its behaviours, seen through that definition, satisfy Consensus's spec
- B. It extends it and adds variables
- C. It copies its invariants
- D. They are unrelated

<details><summary>Answer</summary>

**A** - `chosen` is a refinement mapping: a function of Paxos's state that plays the role of Consensus's variable. `C!Spec` is then checked as a property.

</details>
