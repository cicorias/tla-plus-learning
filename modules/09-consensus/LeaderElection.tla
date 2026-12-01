--------------------------- MODULE LeaderElection ---------------------------
(***************************************************************************)
(* Module 09: electing a leader by majority vote, in the style of Raft.    *)
(* Time is divided into numbered terms. A server that suspects there is no *)
(* leader starts a new term and asks for votes; each server votes at most  *)
(* once per term; a candidate with votes from a majority becomes leader.   *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets, TLC

CONSTANTS
    Servers,        \* the set of servers
    MaxTerm,        \* bound on terms, to keep the model finite
    PersistVotes    \* TRUE: a server remembers its vote across a restart

None == "none"

VARIABLES
    term,           \* term[s]: the latest term server s has seen
    role,           \* role[s]: "follower", "candidate" or "leader"
    votedFor,       \* votedFor[s]: who s voted for in term[s], or None
    votes           \* votes[s]: the servers that have granted s their vote

vars == <<term, role, votedFor, votes>>

\* Any two majorities share at least one server (module 02 homework!).
Quorums == {Q \in SUBSET Servers : 2 * Cardinality(Q) > Cardinality(Servers)}

\* WRONG on purpose, for the homework: "half is enough".
HalfQuorums == {Q \in SUBSET Servers : 2 * Cardinality(Q) >= Cardinality(Servers)}

TypeOK ==
    /\ term \in [Servers -> 0..MaxTerm]
    /\ role \in [Servers -> {"follower", "candidate", "leader"}]
    /\ votedFor \in [Servers -> Servers \cup {None}]
    /\ votes \in [Servers -> SUBSET Servers]

Init ==
    /\ term = [s \in Servers |-> 0]
    /\ role = [s \in Servers |-> "follower"]
    /\ votedFor = [s \in Servers |-> None]
    /\ votes = [s \in Servers |-> {}]

\* s hears nothing from a leader, so it starts an election in a new term
\* and votes for itself.
Timeout(s) ==
    /\ role[s] /= "leader"
    /\ term[s] < MaxTerm
    /\ term' = [term EXCEPT ![s] = @ + 1]
    /\ role' = [role EXCEPT ![s] = "candidate"]
    /\ votedFor' = [votedFor EXCEPT ![s] = s]
    /\ votes' = [votes EXCEPT ![s] = {s}]

\* Candidate c asks v for its vote and v says yes. (Request and reply are
\* collapsed into one step - a common simplification.) v says yes if c's
\* term is newer than anything v has seen, or it is v's current term and v
\* has not voted in it yet.
GrantVote(v, c) ==
    /\ v /= c
    /\ role[c] = "candidate"
    /\ \/ term[c] > term[v]
       \/ term[c] = term[v] /\ votedFor[v] = None
    /\ term' = [term EXCEPT ![v] = term[c]]
    /\ role' = [role EXCEPT ![v] = "follower"]
    /\ votedFor' = [votedFor EXCEPT ![v] = c]
    /\ votes' = [votes EXCEPT ![c] = @ \cup {v}]

BecomeLeader(c) ==
    /\ role[c] = "candidate"
    /\ votes[c] \in Quorums
    /\ role' = [role EXCEPT ![c] = "leader"]
    /\ UNCHANGED <<term, votedFor, votes>>

\* s sees a message from a server in a newer term: it adopts that term and
\* steps down. This is how an old leader finds out it has been replaced.
LearnTerm(s, t) ==
    /\ term[t] > term[s]
    /\ term' = [term EXCEPT ![s] = term[t]]
    /\ role' = [role EXCEPT ![s] = "follower"]
    /\ votedFor' = [votedFor EXCEPT ![s] = None]
    /\ votes' = [votes EXCEPT ![s] = {}]

\* s crashes and restarts. Its term is on disk. Whether its vote is on disk
\* too is the question the two models of this module answer.
Restart(s) ==
    /\ role' = [role EXCEPT ![s] = "follower"]
    /\ votes' = [votes EXCEPT ![s] = {}]
    /\ votedFor' = IF PersistVotes THEN votedFor
                                   ELSE [votedFor EXCEPT ![s] = None]
    /\ UNCHANGED term

Next ==
    \/ \E s \in Servers : Timeout(s) \/ BecomeLeader(s) \/ Restart(s)
    \/ \E s, t \in Servers : GrantVote(s, t) \/ LearnTerm(s, t)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* The safety property of leader election. Note what it does NOT say: two
\* leaders may exist at the same moment, as long as their terms differ.
OneLeaderPerTerm ==
    \A s, t \in Servers :
        (role[s] = "leader" /\ role[t] = "leader" /\ term[s] = term[t]) => s = t

\* ---- Used in module 10 ---------------------------------------------------
\* Witness (expected to be violated): somebody can actually win an election.
NoLeaderEver == \A s \in Servers : role[s] /= "leader"

\* For the SYMMETRY setting: servers are interchangeable.
ServerSymmetry == Permutations(Servers)

=============================================================================
