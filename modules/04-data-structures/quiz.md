# Module 04 quiz — Data structures

### Q1. What is `[a \in {"x", "y"} |-> 0]`?
- A. The set of all functions from {"x", "y"} to {0}
- B. One function, mapping "x" to 0 and "y" to 0
- C. A record with fields a and 0
- D. A sequence of length 2

<details><summary>Answer</summary>

**B** - `|->` builds a single function. The set of functions is written with `->`: `[{"x", "y"} -> {0}]`.

</details>

### Q2. Which correctly says "balance changes only for account a, which gains 5"?
- A. `balance'[a] = balance[a] + 5`
- B. `balance[a]' = balance[a] + 5`
- C. `balance' = [balance EXCEPT ![a] = @ + 5]`
- D. `balance' = balance + 5`

<details><summary>Answer</summary>

**C** - An action must describe the whole next value of the variable. EXCEPT gives a function equal to the old one except at a; `@` is the old entry. A and B constrain one entry only and are rejected by TLC.

</details>

### Q3. What is `Head(Tail(<<"a", "b", "c">>))`?
- A. "a"
- B. "b"
- C. "c"
- D. <<"b", "c">>

<details><summary>Answer</summary>

**B** - Tail drops the first element, giving <<"b", "c">>; Head of that is "b".

</details>

### Q4. What does a config file's `CONSTANTS Accounts = {"alice", "bob"}` do?
- A. Adds two variables to the spec
- B. Fixes the value of the constant for this model
- C. Declares an invariant
- D. Limits the number of states TLC explores

<details><summary>Answer</summary>

**B** - The spec is written for any value of the constant; the config picks one, turning the spec into a concrete, checkable model.

</details>

### Q5. Why does `MessageQueue` keep the variable `received`, which the queue itself never reads?
- A. TLC requires at least three variables
- B. It is a history variable: it records the past so that a property can refer to it
- C. To make the state space larger
- D. It is a mistake

<details><summary>Answer</summary>

**B** - "Messages arrive in order" is a statement about history. Recording history in an extra variable turns it into an ordinary invariant.

</details>

### Q6. You model "the set of nodes that have acknowledged". Why prefer a set over a sequence?
- A. Sets are ordered
- B. Sets allow duplicates
- C. Order is irrelevant here, and a set gives one state where a sequence would give many
- D. Sequences cannot hold node names

<details><summary>Answer</summary>

**C** - <<a, b>> and <<b, a>> are different states carrying the same information. Using a set avoids multiplying the state space by orderings that do not matter.

</details>

### Q7. Which is the right type invariant for a variable holding one message with an id from 1 to 3 and a kind?
- A. `msg \in [id |-> 1..3, kind |-> {"a", "b"}]`
- B. `msg \in [id : 1..3, kind : {"a", "b"}]`
- C. `msg = [id : 1..3, kind : {"a", "b"}]`
- D. `msg \in <<1..3, {"a", "b"}>>`

<details><summary>Answer</summary>

**B** - `[field : Set, ...]` is the set of all records with those fields drawn from those sets. A uses `|->`, which builds a single record whose id field is the whole set 1..3.

</details>
