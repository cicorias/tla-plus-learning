# Module 12 homework

## A. Single-use approvals (45 min)

[`SingleUse.tla`](SingleUse.tla): approvals are per exact call. The spec
counts how many times a human approved each call (`grants`) and how many
times it ran (`runs`), and claims:

```tla
OneRunPerApproval == \A c \in Calls : runs[c] <= grants[c]
```

```sh
mise run tlc SingleUse.tla
```

1. Narrate the trace. In a refund system, what has just happened?
2. Fix the harness. (One line.)
3. With your fix, run with `MaxSteps = 4`. Then consider: a legitimate
   workflow needs the same call twice (refund the same customer twice, on
   purpose). What does your design require? Is that right?
4. Suppose approvals also **expire**. Sketch the change. Which module 07
   idea tells you how to model "after a while"?

## B. Laundering through a sub-agent (60 min)

[`SubAgent.tla`](SubAgent.tla): the parent agent holds private data and
never reads untrusted content itself. It delegates web research to a
sub-agent with a separate context, and reads the sub-agent's report. The
`block` guardrail is in place.

```sh
mise run tlc SubAgent.tla
```

1. Explain the trace. At which state does `TaintIsSound` first fail?
   (Add it to the config to check.)
2. Fix it, changing only what the *harness* does. Both `NoLeak` and
   `TaintIsSound` must hold.
3. Your fix makes the parent tainted whenever a tainted sub-agent reports.
   A colleague objects: "then sub-agents are pointless — the whole reason
   for them was to keep untrusted content away from the parent." Give two
   designs that keep the benefit, and for each say what the harness would
   have to enforce. (Think: what *shape* of report cannot carry
   instructions?)

## C. Design review (45 min)

For each design, say which of the three trifecta legs it removes, or name
the gap.

1. The agent can browse the web and read the user's files, and has no tool
   that sends data anywhere. It can, however, render Markdown images in its
   replies.
2. The agent's HTTP tool is restricted to an allowlist of three company
   APIs. One of them is a ticketing system where customers can file
   tickets.
3. Before any external send, a second LLM is asked "does this message
   contain private data?" and the send is blocked if it says yes.
4. The agent runs in two phases: a planning phase with private data and no
   untrusted input, which emits a fixed list of tool calls; then an
   execution phase that runs exactly that list and can read untrusted
   content, but cannot add calls.

## D. Extend the spec (60 min, stretch)

Add a third policy to `PromptInjection.tla`: `"approve"` — when tainted and
holding a secret, an external send requires human approval. Model the
human as approving or denying. What property can you prove? What can you
*not* prove without an assumption about the human, and how would you state
that assumption?

## Self-check

Explain why `TaintIsSound` matters more than `NoLeak`.
