----------------------------- MODULE Playground -----------------------------
(***************************************************************************)
(* Module 02: a scratchpad for logic and sets.                             *)
(*                                                                         *)
(* There is no system here - no variables, no steps. Each ASSUME is a      *)
(* claim; TLC evaluates all of them and complains about any that is false. *)
(* Change one, re-run, and see what happens.                               *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

\* ---- Propositional logic ------------------------------------------------
ASSUME TRUE /\ TRUE
ASSUME FALSE \/ TRUE
ASSUME ~FALSE
ASSUME (TRUE => FALSE) = FALSE      \* the only way an implication is false
ASSUME FALSE => FALSE               \* "if pigs fly then 1 = 2" is true!
ASSUME FALSE => TRUE
ASSUME (TRUE <=> TRUE) /\ (FALSE <=> FALSE)

\* ---- Sets ---------------------------------------------------------------
ASSUME 2 \in {1, 2, 3}
ASSUME 4 \notin {1, 2, 3}
ASSUME {1, 2, 2, 3} = {3, 2, 1}                 \* no order, no duplicates
ASSUME {1, 2} \cup {2, 3} = {1, 2, 3}           \* union
ASSUME {1, 2} \cap {2, 3} = {2}                 \* intersection
ASSUME {1, 2, 3} \ {2} = {1, 3}                 \* difference
ASSUME {1, 2} \subseteq {1, 2, 3}               \* subset
ASSUME 1..4 = {1, 2, 3, 4}                      \* integer range
ASSUME Cardinality({"a", "b", "c"}) = 3         \* size
ASSUME SUBSET {1, 2} = {{}, {1}, {2}, {1, 2}}   \* all subsets (power set)
ASSUME UNION {{1, 2}, {2, 3}, {9}} = {1, 2, 3, 9}

\* ---- Building sets ------------------------------------------------------
ASSUME {x \in 1..10 : x % 2 = 0} = {2, 4, 6, 8, 10}    \* filter
ASSUME {x * x : x \in 1..4} = {1, 4, 9, 16}            \* map

\* ---- Quantifiers --------------------------------------------------------
ASSUME \A x \in {2, 4, 6} : x % 2 = 0           \* for all
ASSUME \E x \in {1, 2, 3} : x > 2               \* there exists
ASSUME \A x \in {} : FALSE                      \* vacuously true!
ASSUME ~(\E x \in {} : TRUE)
\* "not all" is the same as "some not":
ASSUME ~(\A x \in 1..5 : x < 5) <=> (\E x \in 1..5 : ~(x < 5))

\* ---- CHOOSE: pick a value that satisfies a condition --------------------
ASSUME (CHOOSE x \in 1..10 : x * x = 49) = 7

\* ---- Definitions --------------------------------------------------------
Evens(S) == {x \in S : x % 2 = 0}
Max(S)   == CHOOSE m \in S : \A x \in S : x <= m
IsPrime(n) == n > 1 /\ \A d \in 2..(n - 1) : n % d /= 0

ASSUME Evens(1..6) = {2, 4, 6}
ASSUME Max({3, 9, 4}) = 9
ASSUME {n \in 1..20 : IsPrime(n)} = {2, 3, 5, 7, 11, 13, 17, 19}

\* ---- IF and LET ---------------------------------------------------------
Abs(a, b) == IF a > b THEN a - b ELSE b - a
ASSUME Abs(3, 10) = 7
ASSUME LET s == {1, 2, 3} IN Cardinality(s \X s) = 9   \* \X is the product

=============================================================================
