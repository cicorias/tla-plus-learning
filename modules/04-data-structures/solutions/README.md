# Module 04 — solutions

## 1. Stress the bank

1. The reachable states are the ways of splitting the total money among the
   accounts. With 3 accounts and 9 units that is 55 states; with 12 units
   (StartBalance = 4) it is 91; four accounts with 12 units give 455.
   Growth is polynomial in the money and exponential in the accounts — a
   first taste of state explosion.
2. `MoneyConserved` breaks, and rightly: it says the total equals the
   starting total, which is no longer the design. Add a variable `deposited`
   that `Deposit` increases, and state
   `Sum(balance, Accounts) = StartBalance * Cardinality(Accounts) + deposited`.
   The invariant was not wrong before; the *requirement* changed, and the
   property has to change with it.
3. The state space becomes infinite, so TLC never finishes. Bound it: add a
   guard such as `deposited < MaxDeposits`, or use a state constraint
   (module 10).

## 2. Break the queue

1. `InOrder` — the consumer sees 2 before 1.
2. `Bounded` — the queue reaches `Capacity + 1`.
3. `NothingLost` — the same message is counted in both `queue` and
   `received`. (`InOrder` fails too once the head is received twice;
   which one TLC reports first depends on the order in the config file and
   on which violation is closer to the initial state.)

## 3. The car park

See [`ParkingLot.tla`](ParkingLot.tla):

```sh
mise run tlc solutions/ParkingLot.tla
```

Points to compare with your own:

- `spot \in [Spots -> Cars \cup {Empty}]` — "a car or nothing" is modelled
  by adding a marker value to the set. `Empty == "empty"` works because no
  car is called "empty".
- Two helper definitions turn structures back into sets so that the
  invariants read naturally:

  ```tla
  Parked  == {spot[s] : s \in Spots} \ {Empty}
  InQueue == {waiting[i] : i \in 1..Len(waiting)}
  ```

- `Park(s)` lets the head of the queue take *any* empty spot: the choice of
  spot is nondeterministic (`\E s \in Spots`), the choice of car is not.

Answers:

- 3 cars and 2 spots give **58** distinct states.
- Without the guard, a parked car can arrive again, so `ParkedOrWaiting`
  fails; it can also join the queue twice (`NoQueueJumping`) and then park in
  a second spot (`NoDoubleParking`). TLC reports whichever it reaches first.
- Sketch: give each car and each spot a size (two more constants, as
  functions), and change `Park` to take the first car *in the queue that
  fits*, which means removing from the middle of a sequence rather than
  `Tail`. A small helper `Remove(seq, i)` does it.
