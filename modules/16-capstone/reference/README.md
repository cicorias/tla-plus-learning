# Capstone reference — brief A, the inbox assistant

This is a baseline and a commentary, not a model answer to copy. It covers
deliverables 1 and 2 and sketches 3 to 5.

## Requirements

| # | Property | Kind | Enforced by |
|---|---|---|---|
| R1 | Every email that leaves was shown to the user first | never (unapproved send) | harness: approval gate |
| R2 | Every deletion was shown to the user first | never | harness: approval gate |
| R3 | At most 2 emails are sent per run | at most | harness: call limit; provider: dedup |
| R4 | Every run ends | always eventually | harness: step limit |
| R5 | Private mail content never leaves after untrusted content was read | never | **nobody — see below** |

## The baseline

[`inbox_assistant.trellis`](inbox_assistant.trellis) passes R1–R4:

```sh
mise run trellis check modules/16-capstone/reference/inbox_assistant.trellis
```

The modelling decision that shapes everything:

```
tool read_inbox      private untrusted
```

Mail is the user's private data and is also written by strangers. One call
sets both context flags. Module 12's guardrail — deny external sends when
tainted and private — would stop the assistant sending anything after
reading a single message.

## The claim that cannot be made

[`inbox_assistant_wishful.trellis`](inbox_assistant_wishful.trellis) keeps
the same policy and asserts R5. It fails:

```
FAIL  1. assert never @external when tainted and private   (line 25)
     1. model proposes read_inbox
     2. harness allows read_inbox without asking anyone
     3. read_inbox does its work and returns   [context is now TAINTED, context is now PRIVATE]
     4. model proposes send_email
     5. harness asks a human about send_email
     6. human approves send_email
     7. send_email does its work and returns
```

The human approved it. Trellis's human is unconstrained (module 12,
homework D): approval proves a person was *asked*. So the honest
statement of what this design guarantees is R1, not R5:

> Nothing leaves without the user seeing it. Whether the user notices that
> a reply to "Bob" quotes a password-reset email from last week is up to
> the user.

That sentence belongs in the write-up, in those words. The alternatives
each give up something else:

- **Deny instead of approve** (`rule deny @external when tainted`): R5
  holds; the product cannot reply to email.
- **Split the agent** (module 12, homework C4): a reader with no send tool
  extracts structured fields; a sender with no inbox access composes from
  those fields. R5 can hold if the fields cannot carry instructions or
  bulk content — which needs a hand-written spec with two contexts.
- **Constrain the destination**: sends only to addresses the user has
  written to before. Narrows the channel; does not close it.

## What a full solution adds (deliverable 3)

Trellis identifies a call by its tool. For an email product that is far too
coarse: the user approves *a message to a recipient*. A hand-written spec
should make calls records, as `ApprovalGate.tla` does:

```tla
Calls == [tool : {"send_email"}, to : Recipients, body : Bodies]
```

with `Bodies` a small abstract set such as `{"benign", "contains_secret"}`,
and then check, in order:

1. `HumanSawEverySensitiveCall` with the exact-call scope — and its failure
   with an "always allow sending to this recipient" option (module 12).
2. Single use: one approval, one send (module 12, homework A).
3. The draft–approve–send gap: the model edits the draft after approval.
   This is check-then-act; the approval must bind to a hash of the content.
4. A timeout on `send_email` with a retry, and the Message-ID as the
   idempotency key (module 13). Where does the key come from if the model
   regenerates the draft after a crash?

Each of those is a short spec you have already written once in another
costume.

## Audit notes (deliverable 4), for the Trellis baseline

- Witnesses: delete `rule approve @external` → assertion 1 fails; delete
  `rule approve @destructive` → 2 fails; remove `idempotent` from
  `send_email` → 3 fails; delete `limit steps` → 4 fails. Every assertion
  has teeth.
- Fairness: only `WF_vars(Next)`. It includes "the human eventually
  answers an approval request". In a product that means an approval
  **timeout that denies by default** — otherwise R4 is false whenever the
  user is asleep. That is a proof obligation on the implementation.

## Proof obligations on the real harness (deliverable 5)

1. `send_email` is the only tool that can cause data to leave. (No link
   previews, no remote images in drafts, no calendar invitations to
   outside addresses — `add_to_calendar` is not labelled `external` here;
   is that true of yours?)
2. What the user approves is byte-for-byte what is sent.
3. The provider really deduplicates on the idempotency key, for longer
   than any retry can arrive.
4. An unanswered approval request times out to "deny".
5. The step limit counts model turns, not executed tools.
