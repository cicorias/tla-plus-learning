# Module 00 quiz — Orientation

Take it in the terminal with `mise run quiz 00`, or read on.

### Q1. What does a model checker do?
- A. Runs your program many times with random inputs
- B. Explores every state a specification can reach and checks a property in each
- C. Translates a specification into production code
- D. Proves that your source code has no bugs

<details><summary>Answer</summary>

**B** - It explores the specification's reachable states exhaustively. Random execution is testing or fuzzing; TLC neither generates code nor inspects your source.

</details>

### Q2. A TLA+ specification is best described as...
- A. A mathematical description of what a system is allowed to do
- B. A set of unit tests
- C. A program in a low-level language
- D. A configuration file for a database

<details><summary>Answer</summary>

**A** - A spec is a formula describing the allowed behaviours of a design. It is not executed like a program.

</details>

### Q3. Which problem is the best fit for TLA+?
- A. Making a sorting function 10% faster
- B. Checking that a web page looks right on a phone
- C. Deciding whether a retry protocol between three services can charge a customer twice
- D. Finding a typo in a SQL query

<details><summary>Answer</summary>

**C** - Concurrency, messages, retries and failure are where exhaustive exploration of orderings pays off. The others are performance, visual and single-statement problems.

</details>

### Q4. TLC reports no errors for your design with 3 servers. Which statement is accurate?
- A. The design is proven correct for any number of servers
- B. Nothing useful has been learned
- C. The implementation in code is bug-free
- D. The 3-server instance has been exhaustively checked; larger instances have not

<details><summary>Answer</summary>

**D** - TLC checks the finite model you give it. Small models find most design bugs, which is valuable, but that is evidence and not proof for larger sizes - and it says nothing about the code.

</details>

### Q5. In this course, "formal verification for LLM systems" means...
- A. Verifying the system around the model while assuming the model may output anything
- B. Proving properties of the neural network's weights
- C. Proving that a model's answers are factually correct
- D. Asking one LLM to grade another

<details><summary>Answer</summary>

**A** - The model is treated as an unconstrained component; the loop, permissions, approvals and retries around it are what get verified.

</details>

### Q6. What is a counterexample (error trace)?
- A. A list of syntax errors in the spec
- B. A step-by-step behaviour, allowed by the spec, that violates the property
- C. A test case that passed
- D. The state the system starts in

<details><summary>Answer</summary>

**B** - It is a concrete sequence of states, each step permitted by the spec, ending in (or looping through) a violation. Reading these is the main skill of module 01.

</details>
