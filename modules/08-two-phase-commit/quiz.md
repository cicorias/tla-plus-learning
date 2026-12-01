# Module 08 quiz — Two-phase commit and refinement

### Q1. What is the purpose of `TCommit.tla`?
- A. It is an optimised implementation of two-phase commit
- B. It specifies what any commit protocol must achieve, without saying how
- C. It models network failures
- D. It is a test harness for TwoPhase

<details><summary>Answer</summary>

**B** - TCommit is the requirement as an abstract state machine: no messages, no coordinator, and an action that reads global state. Protocols are judged against it.

</details>

### Q2. In two-phase commit, when may the transaction manager send Commit?
- A. As soon as one resource manager has prepared
- B. When a majority have prepared
- C. When all resource managers have prepared
- D. At any time

<details><summary>Answer</summary>

**C** - Atomic commit needs unanimity: every participant must have promised. (Majorities belong to consensus, module 09.)

</details>

### Q3. "TwoPhase refines TCommit" means...
- A. TwoPhase has fewer states than TCommit
- B. Every behaviour of TwoPhase, viewed through rmState, is a behaviour TCommit allows
- C. Every behaviour of TCommit is a behaviour of TwoPhase
- D. The two specs have the same actions

<details><summary>Answer</summary>

**B** - Refinement is behaviour inclusion after hiding (or mapping) the implementation's extra state. The implementation may have fewer behaviours, never more.

</details>

### Q4. The step TMRcvPrepared changes only tmPrepared. How does it relate to TCommit's spec?
- A. It violates TCSpec
- B. It corresponds to a Prepare step
- C. It is a stuttering step of TCommit, which TCSpec permits
- D. It must be hidden from TLC

<details><summary>Answer</summary>

**C** - rmState is unchanged, so from TCommit's viewpoint nothing happened. `[][TCNext]_rmState` allows exactly such steps; this is what stuttering is for.

</details>

### Q5. What does `TC == INSTANCE TCommit` do when TwoPhase also declares RM and rmState?
- A. Causes a name clash error
- B. Substitutes TwoPhase's RM and rmState for TCommit's, making TC!TCSpec a formula about TwoPhase's state
- C. Runs TCommit as a separate process
- D. Copies TCommit's variables into TwoPhase as new variables

<details><summary>Answer</summary>

**B** - Identically named constants and variables are substituted implicitly. For different names or representations you add `WITH name <- expression`.

</details>

### Q6. The transaction manager crashes after an RM has prepared. What is true of two-phase commit?
- A. Consistency can be violated
- B. The prepared RM can safely abort after a timeout
- C. The prepared RM is blocked until the TM recovers; consistency is preserved
- D. The other RMs elect a new TM

<details><summary>Answer</summary>

**C** - A prepared RM cannot abort (the TM may have committed elsewhere) and cannot commit (it may have aborted). 2PC sacrifices liveness, never safety.

</details>

### Q7. Why can a refinement check fail earlier in a trace than the invariant `Consistent`?
- A. TLC checks properties before invariants
- B. Refinement constrains every step, so it flags the first illegal transition rather than a later bad state
- C. Refinement checks are run in simulation mode
- D. It cannot

<details><summary>Answer</summary>

**B** - Committing while another RM is still working is a step TCommit forbids, even though no committed/aborted pair exists yet.

</details>

### Q8. You delete an action from a correct protocol spec, and all safety and refinement checks still pass. What should you conclude?
- A. The action was dead code in the real system
- B. Removing behaviours cannot violate safety; you need a witness check to notice lost functionality
- C. TLC has a bug
- D. The protocol is now more correct

<details><summary>Answer</summary>

**B** - Safety and refinement say "nothing outside the allowed set happens". A spec that does less still satisfies them. Reachability witnesses guard against that.

</details>
