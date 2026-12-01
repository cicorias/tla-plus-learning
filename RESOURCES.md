# Further reading

Where to go after — or alongside — this course. Web addresses change; if a
link is dead, search for the title.

## TLA+ itself

- **Leslie Lamport, *Specifying Systems*** — the reference book, free from
  the author's site. Part I is a tutorial; the rest is the definition of
  the language. <https://lamport.azurewebsites.net/tla/book.html>
- **Leslie Lamport, the TLA+ Video Course** — lectures by the language's
  creator, with exercises. The Die Hard and two-phase commit examples in
  this course follow his.
  <https://lamport.azurewebsites.net/video/videos.html>
- **The TLA+ home page** — tools, papers, links to everything.
  <https://lamport.azurewebsites.net/tla/tla.html>
- **Hillel Wayne, *Learn TLA+*** — a free online book, PlusCal-first,
  practical. <https://learntla.com>
- **Hillel Wayne, *Practical TLA+*** (Apress) — the book-length version.
- **TLA+ Examples** — a large, community-maintained collection of specs:
  Paxos, Raft, and many others.
  <https://github.com/tlaplus/Examples>
- **The TLA+ tools** — source, releases and issue tracker for TLC and the
  PlusCal translator. <https://github.com/tlaplus/tlaplus>

## In industry

- **Newcombe, Rath, Zhang, Munteanu, Brooker and Deardeuff, "How Amazon
  Web Services Uses Formal Methods"**, *Communications of the ACM*, 2015 —
  the paper that made TLA+ respectable in industry. Short and readable.
- **Diego Ongaro and John Ousterhout, "In Search of an Understandable
  Consensus Algorithm"** — the Raft paper; Ongaro's dissertation includes a
  TLA+ specification.
- **Leslie Lamport, "Paxos Made Simple"** — eleven pages.
- **Martin Kleppmann, *Designing Data-Intensive Applications*** — not
  about TLA+, but the best single account of the problems Part II models.
  His article "How to do distributed locking" is the source of the fencing
  token discussion in module 15.
- **Fischer, Lynch and Paterson, "Impossibility of Distributed Consensus
  with One Faulty Process"**, 1985 — the FLP result mentioned in module 09.

## Other tools mentioned in module 14

Check each project's documentation for its current state.

- **Apalache** — a symbolic model checker for TLA+.
  <https://apalache-mc.org>
- **TLAPS** — the TLA+ proof system, for proofs that hold for all sizes.
  <https://proofs.tlapl.us>
- **Quint** — a specification language in the TLA family with
  programming-language syntax and types. <https://quint-lang.org>
- **P** — communicating state machines with systematic testing.
  <https://p-org.github.io/P/>
- **FizzBee** — a Python-flavoured specification language.
  <https://fizzbee.io>
- **Alloy** — relational modelling with bounded analysis.
  <https://alloytools.org>

## LLM systems

The engineering literature here moves quickly and most of it is informal.
Read it with Part III's question in mind: *which component enforces this,
and what is being assumed about the model?*

- **Simon Willison's writing on prompt injection**, including the "lethal
  trifecta" framing used in module 12. <https://simonwillison.net>
- **OWASP Top 10 for LLM Applications** — a catalogue of failure classes,
  several of which are the properties in modules 11–13.
- **Research on design patterns for securing LLM agents against prompt
  injection** — look for work on separating planning from execution,
  dual-model ("privileged / quarantined") designs, and capability-based
  approaches. These are the designs behind module 12's homework C4 and the
  sub-agent discussion.
- **Documentation of durable-execution frameworks** (workflow engines that
  checkpoint and resume) — for how idempotency and determinism are handled
  in practice; the background to module 13.

## Practice

The fastest way to get good is to specify small things often.

1. Re-do a homework from memory a month after finishing the course.
2. Take a design document from work and write the one-page spec of its
   riskiest protocol. Bring the counterexample to the review.
3. Read one spec from the TLA+ Examples repository a week. Audit it with
   module 15's checklist.
4. When an incident happens, ask whether a 50-line spec would have found
   it. Write it. Keep it.
