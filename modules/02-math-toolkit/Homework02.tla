----------------------------- MODULE Homework02 -----------------------------
(***************************************************************************)
(* Module 02 homework. Replace each TODO definition so that every ASSUME   *)
(* holds. Do not change the ASSUME lines. See homework.md.                 *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

\* 1. The smallest element of a non-empty set of numbers.
Min(S) == 0                                        \* TODO

\* 2. The set of divisors of n (including 1 and n).
Divisors(n) == {}                                  \* TODO

\* 3. TRUE exactly when S and T have no element in common.
Disjoint(S, T) == TRUE                             \* TODO

\* 4. All two-element subsets of S.
Pairs(S) == {}                                     \* TODO

\* 5. TRUE exactly when Q is a majority of the set All
\*    (Q is a subset of All containing more than half of its elements).
IsMajority(Q, All) == FALSE                        \* TODO

\* 6. TRUE exactly when every two majorities of All share an element.
\*    (This fact is the heart of every consensus algorithm in module 09.)
MajoritiesOverlap(All) == FALSE                    \* TODO

-----------------------------------------------------------------------------
ASSUME Min({7, 3, 9}) = 3
ASSUME Min({5}) = 5
ASSUME Divisors(12) = {1, 2, 3, 4, 6, 12}
ASSUME Divisors(7) = {1, 7}
ASSUME Disjoint({1, 2}, {3, 4})
ASSUME ~Disjoint({1, 2}, {2, 3})
ASSUME Disjoint({}, {1})
ASSUME Pairs({1, 2, 3}) = {{1, 2}, {1, 3}, {2, 3}}
ASSUME Pairs({1}) = {}
ASSUME IsMajority({1, 2}, {1, 2, 3})
ASSUME ~IsMajority({1}, {1, 2})
ASSUME ~IsMajority({1, 9}, {1, 2, 3})
ASSUME MajoritiesOverlap(1..3) /\ MajoritiesOverlap(1..4) /\ MajoritiesOverlap(1..5)

=============================================================================
