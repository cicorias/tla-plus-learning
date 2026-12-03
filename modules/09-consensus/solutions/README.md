# Module 09 — solutions

## 1. Half is not enough

1. s1 and s2 both time out into term 1 and vote for themselves. s3 votes
   for s1; s4 votes for s2. Each candidate has 2 of 4 votes — "at least
   half" — and both become leader. TLC's trace is this one, up to the names.
2. With 3 servers, "at least half" means at least 1.5, i.e. 2 — the same as
   a majority. No violation. With 5 it means at least 2.5, i.e. 3: again a
   majority. The two definitions differ only for **even** sizes, which is
   why a test cluster of 3 would never have shown the bug. Model checking
   several sizes is cheap insurance.

## 2. Breaking the voting rule

1. `OneLeaderPerTerm` fails: a server votes for two candidates in one term.
2. Same failure — it is the same weakening, written differently.
3. Safety holds — and TLC reaches slightly *more* states than before, not
   fewer. What is lost: a server that learns of a new term through
   `LearnTerm` keeps a `votedFor` left over from the old term, so it cannot
   vote in the new term (the equal-term case requires `votedFor = None`).
   Elections fail more often and have to be re-run in a still higher term:
   an availability regression that no safety check sees.

   How to find out: state what a *sensible* state looks like and check
   that. A vote should always be for a candidate in the voter's current
   term or later:

   ```tla
   VoteIsCurrent ==
       \A s \in Servers : votedFor[s] /= None => term[votedFor[s]] >= term[s]
   ```

   This holds for the original spec and fails for the mutated one. Cheap
   "this would be nonsense" invariants are one of the best habits in
   specification; module 10 has more.

## 3. What must be durable

1. No.
2. A server votes in term 1, restarts with `term = 0` but remembers
   `votedFor`. A candidate in term 1 now looks *newer* than the server's
   term, so the "newer term" branch of `GrantVote` applies and it votes
   again in term 1. `votedFor` only means anything as "my vote **in term
   t**". The pair (term, vote) is one fact and must be persisted together,
   atomically.

## 4. Paxos

1. In ballot 0 a quorum votes for one value and it is chosen. The leader of
   ballot 1 collects promises from a quorum — at least one of which reports
   the ballot-0 vote — and proposes the *other* value regardless. A quorum
   votes for it in ballot 1: two values chosen. The ignored information is
   the `mbal` / `mval` fields of the 1b messages.
2. `{0, 1}`: 3,921 distinct states, about a second. `{0, 1, 2}`: 185,369
   distinct states and several seconds. One more ballot multiplied the
   state space by nearly fifty: `msgs` is a subset of a set of possible
   messages, and the number of subsets grows exponentially.
3. Nothing is violated, though the state space grows (3,921 → 30,753). An
   acceptor can now answer the same ballot again after it has voted, which
   adds a second, more up-to-date promise; extra promises never hurt. In
   `Phase2b` the comparison *must* be `>=`: the acceptor promised ballot b
   in phase 1 (`maxBal[a] = b`) and must be able to vote in that same
   ballot. In `Phase1b`, `>` merely avoids redundant messages.
4. `Agreement` fails. The leader of a ballot can now send two 2a messages
   with different values, and nothing stops an acceptor voting for both in
   the same ballot (`m.bal >= maxBal[a]` is still true). Each value collects
   2b messages from a quorum, so both are chosen. The guard stands for
   "each ballot has exactly one leader, and it proposes one value" — in
   practice ensured by giving every server its own disjoint set of ballot
   numbers and having it remember what it proposed.
