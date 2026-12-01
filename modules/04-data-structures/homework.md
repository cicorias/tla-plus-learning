# Module 04 homework

## 1. Stress the bank (20 min)

1. In `Bank.cfg`, predict how the number of distinct states changes if
   `StartBalance` goes from 3 to 4. Run it. Then try four accounts.
2. Add an action `Deposit(a, amount)` that adds money from outside the bank.
   Which invariant breaks? Is the invariant wrong, or the action? Rewrite the
   invariant so that it is true again. (Hint: you need a history variable.)
3. What does TLC do when `Deposit` makes balances grow without limit?

## 2. Break the queue (20 min)

In a copy of `MessageQueue.tla`, introduce each bug in turn, predict which
invariant catches it, and run TLC to confirm.

1. `Receive` takes the *last* element of the queue instead of the first.
2. `Send` forgets the `Len(queue) < Capacity` guard.
3. `Receive` forgets to remove the message from the queue.

## 3. The car park (90 min)

Write `ParkingLot.tla` from scratch.

- Constants: `Cars` (a set of cars) and `Spots` (a set of parking spots).
- A car **arrives** and joins the back of a queue at the barrier. A car that
  is already parked or already queueing cannot arrive again.
- The car at the **front** of the queue can **park** in any empty spot.
- A parked car can **leave**, freeing its spot.

State: decide what the variables are. (Suggestion: a function from spots to
"the car there, or a marker for empty", and a sequence for the queue.)

Invariants to state and check:

1. `TypeOK`
2. No car is in two spots at once.
3. No car is both parked and queueing.
4. No car appears twice in the queue.

Use 3 cars and 2 spots. Then answer:

- How many distinct states are there?
- Remove the "cannot arrive again" guard. Which invariants fail?
- What would have to change so that the queue is first-come-first-served
  *per spot size* (small cars, large spots)? Sketch only.

## Self-check

Without looking: write the expression for "the function `votes` with server
`s`'s entry changed to `TRUE`", and the type invariant for `votes`.
