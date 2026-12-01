-------------------------------- MODULE Bank --------------------------------
(***************************************************************************)
(* Module 04: functions. A bank is a function from accounts to balances.   *)
(* People transfer money between accounts. Money must never be created or  *)
(* destroyed, and no account may go below zero.                            *)
(***************************************************************************)
EXTENDS Integers, FiniteSets

CONSTANTS
    Accounts,       \* the set of accounts, e.g. {"alice", "bob"}
    StartBalance,   \* what every account starts with
    MaxTransfer,    \* the largest amount one transfer may move
    CheckFunds      \* TRUE: the bank refuses transfers it cannot cover

ASSUME StartBalance \in Nat /\ MaxTransfer \in Nat /\ CheckFunds \in BOOLEAN

VARIABLE balance    \* balance[a] is the money in account a

TypeOK == balance \in [Accounts -> Int]

Init == balance = [a \in Accounts |-> StartBalance]

Transfer(from, to, amount) ==
    /\ from /= to
    /\ CheckFunds => amount <= balance[from]
    /\ balance' = [balance EXCEPT ![from] = @ - amount,
                                  ![to]   = @ + amount]

Next == \E from, to \in Accounts, amount \in 1..MaxTransfer :
            Transfer(from, to, amount)

Spec == Init /\ [][Next]_balance

-----------------------------------------------------------------------------
\* Sum of f[x] for all x in S. TLA+ has no loops; recursion does the job.
RECURSIVE Sum(_, _)
Sum(f, S) ==
    IF S = {} THEN 0
    ELSE LET x == CHOOSE y \in S : TRUE
         IN  f[x] + Sum(f, S \ {x})

MoneyConserved == Sum(balance, Accounts) = StartBalance * Cardinality(Accounts)

NoOverdraft == \A a \in Accounts : balance[a] >= 0

=============================================================================
