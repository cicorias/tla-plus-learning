# Module 00 homework

No solutions file for this one: the answers are yours.

## 1. Get set up (20 min)

1. Install the tools as described in the
   [main README](../../README.md#setup-5-minutes).
2. Run `mise run doctor` and confirm four `ok` lines.
3. Run `mise run check 01`. One line reports `invariant Safe`. Open the
   `.cfg` file it names and read its first line. In your own words: why is
   a failing spec counted as a passing check?
4. Run `mise run quiz 00`.

## 2. Find the interleavings (20 min)

Think of three systems you use or have built in which two things can
happen "at the same time" — two users, two servers, a retry and a reply, a
person and an automated job. For each, write down:

- the two activities;
- one ordering of their steps that would be harmless;
- one ordering that might not be.

You do not need to know whether the bad ordering is really possible. Keep
the list; by module 07 you will be able to find out.

## 3. Set a goal (10 min)

Write one sentence beginning "By the end of this course I want to be able
to check whether ...". Make it about a real system. You will come back to
it in the capstone.

## Optional reading

The first three pages of "How Amazon Web Services Uses Formal Methods"
(see [RESOURCES.md](../../RESOURCES.md)). Note which kinds of bug the
authors say testing did not find.
