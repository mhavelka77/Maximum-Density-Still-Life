# Maximum Density Still Life

A homework project solution, converting a [still-life problem](https://www.csplib.org/Problems/prob032/) variant into a CNF formula and solving it using glucose.

Prerequisites: 

- Python3 
- glucose-syrup binary in PATH (I used Glucose 4.2.1)


# Documentation

## Problem description

The Game of life is a simple concept, invented by John Horton Conway. It's description as per the [problem page](https://www.csplib.org/Problems/prob032/):

Life is played on a squared board, considered to extend to infinity in all directions. Each square of the board is a cell, which at any time during the game is either alive or dead. A cell has eight neighbours.

The configuration of live and dead cells at time t leads to a new configuration at time t+1 according to the rules of the game:

- if a cell has exactly three living neighbours at time t, it is alive at time t+1
- if a cell has exactly two living neighbours at time t it is in the same state at time t+1 as it was at time t
- otherwise, the cell is dead at time t+1

A stable pattern, or still-life, is not changed by these rules. Hence, every cell that has exactly three live neighbours is alive, and every cell that has fewer than two or more than three live neighbours is dead. (An empty board is a still-life, for instance.)

The original problem as per the website is to find the densest possible still-life pattern (meaning the largest number of live cells) that can be fitted into a NxN grid.

To convert this into a yes/no problem, we ask the question: For a given N and K, is there a still-life configuration on NxN grid, with at least K live cells?

To put it more precisely:

- The parameters are N (size of the grid) and K (how many live cells we want at least), with 1 <= K <= N*N.
- The decision variables are simply the cells of the NxN grid, each one is either alive or dead. Everything outside of the grid is dead.
- The constraints are that every live cell has 2 or 3 live neighbours (otherwise it would die), no dead cell has exactly 3 live neighbours (otherwise it would come alive), and at least K cells of the grid are alive. The second one has to hold on the whole infinite board, so also for the dead cells around the grid.

If such pattern exists the answer is yes and the script prints it. The maximum density for a given N is then just the largest K where the answer is still yes.

## Encoding

### Initial Ideas

The idea of the encoding is very simple - we encode each cell in the NxN grid as a separate variable.
Thus, once we are able to come up with a logical theory including those variables that satisfies our problem, the model found by a SAT solver is trivial to decode back to the pattern - TRUE value for a cell variable indicates it's alive and FALSE means it's dead.

We then need to encode the following into our logical theory:
- The variable assignment has to satisfy the still-life rules. 
- There needs to be at least K live cells.

#### Encoding of Still-life rules

For the still-life rules, we must ensure that every dead cell stays dead, and every alive cell stays alive. 
This will require going through all the cells in the grid and for each one, encoding some rules according to the game of life, that ensure that.

To achieve a result in CNF, we can think about this as banning all different possible ways a cell could change. Since there are always 8 neighbors of a cell for each 1 cell, there are 2^9 = 512 possible values they can be arranged in.
Since this is a constant for every NxN square, we can just enumerate all of those 512 constalations of cells and if some would break the still-life rule, we "ban" it using a single clause.

This will work except for the edges of the grid, where weirdness could happen with cells beyond the original grid. (Rules of this problem say that we are isolated to this grid, but it is placed in an infinite grid, so we have to consider the cells beyond it aswell.)
Basically this means that all the cells beyond this grid have to stay dead.
To achieve this, I will consider two shells around the NxN grid, thus making the grid (N+4)x(N+4). 
For the inner shell, all the normal rules will apply as for the rest of the normal grid, but additionally, a negated clause will be added for each of the variables, stating they have to start (and thus remain) dead. The very outer shell will only get the negation.

#### Encoding of the number requirement 

The initial naive idea that comes to mind is to simply try to enumerate all possibilities of how at least K live cells could exist. This however immediately explodes into astronomical values due the exponential nature of picking a subset out of the set. It also naturally gives a formula in DNF which is not what we aim for.

A better idea is to implement additional counter variables, that for each i,k say if there is at least k live cells in the first i cells.
This can then be elegantly expressed in formulas, because if a certain variable like this for i,k is true, it must mean that either the variable for i-1,k is true, or i-1,k-1 is true and also the i-th cell is alive. 
This gives a nice inductive expression for each of those variables and doesn't scale exponentially.

To simplify development, this counting mechanism is implemented on top of all the variables in the entended N+4 grid (as described above). Correctness is unaffected since the shell variables are guaranteed to remain 0, and it only affects time and space by a factor, doesn't change the complexity.

### Formal description of Encoding

Let P = N+4 be the size of the extended grid (with both shells) and M = P*P the number of all it's cells. I number the rows and columns from 0 to P-1, so the original grid is in rows and columns 2 to N+1.

There are two kinds of variables:

- `x(r,c)` for every cell of the extended grid, true if the cell is alive. In the DIMACS file it has the number `r*P + c + 1`, so the cell variables are numbered 1 to M. I will also write `x(i)` for the cell variable with number i.
- `s(i,j)` for i = 1..M and j = 1..K, which says "at least j of the cells x(1), ..., x(i) are alive". It's number is `M + (i-1)*K + j`.

So M + M*K variables in total.

And these are the clauses:

1. Shells are dead. Every cell in one of the two shells (so r or c is 0, 1, P-2 or P-1) gets

    `¬x(r,c)`

2. Still-life rules. For every cell which is not in the outer shell (1 <= r,c <= P-2) we take the cell and its 8 neighbours, so 9 variables y0, ..., y8 where y0 is the cell itself. The cell would change if it's alive and doesn't have 2 or 3 live neighbours, or if it's dead and has exactly 3. We go through all the 512 assignments of 0/1 to those 9 variables and for each one where the cell would change we add the clause

    `l0 ∨ l1 ∨ ... ∨ l8`, where `li = ¬yi` if yi is 1 in the assignment and `li = yi` if it is 0.

    Such clause is false only in that one assignment, so it bans exactly that. 228 of the 512 assignments get banned this way (172 where the cell is alive and 56 where it's dead).

3. The counter. For every i = 1..M and j = 1..K we want `s(i,j) → s(i-1,j) ∨ (x(i) ∧ s(i-1,j-1))`, which in CNF is two clauses:

    `¬s(i,j) ∨ s(i-1,j) ∨ x(i)`

    `¬s(i,j) ∨ s(i-1,j) ∨ s(i-1,j-1)`

    For i = 0 or j = 0 there are no variables. s(0,j) is always false so we just leave it out of the clause, and s(i,0) is always true so for j = 1 the second clause is skipped completely.

4. And finally the number requirement:

    `s(M,K)`

The implication in 3. only goes one way and the other direction is not needed. We only ever require s(M,K) to be true, and whenever some s(i,j) is true it needs a reason in the row i-1. If we follow those reasons from s(M,K) all the way back to the first cell, the second index has to get from K down to 0 and it can only drop by one at a cell which is alive, so at least K cells have to be alive. And the other way around, if at least K cells are alive, we can just set every s(i,j) to what it means and all the clauses hold.

The number of clauses is `(P*P - N*N) + 228*(N+2)^2 + M*(2K-1) + 1`, so for example N=8 and K=36 gives 5328 variables and 33105 clauses.

Decoding is then trivial - the values of `x(r,c)` for 2 <= r,c <= N+1 are the pattern and everything else is ignored.


## User documentation

Basic usage:

```
python3 main.py [-h] [-k INPUTK] [-n INPUTN] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}] [-r {0,1}]
```

Command-line options:

* `-h`, `--help` : Show a help message and exit.
* `-n INPUTN`, `--inputN INPUTN` : Size of the NxN grid. Default: 8.
* `-k INPUTK`, `--inputK INPUTK` : Minimal number of live cells of the still life solution. Default: 36.
* `-i INPUT`, `--input INPUT` : Instance file containing two numbers, N and K. Overrides `-n` and `-k`.
* `-o OUTPUT`, `--output OUTPUT` : Output file for the DIMACS format (i.e. the CNF formula). Default: "formula.cnf".
* `-s SOLVER`, `--solver SOLVER` : The SAT solver to be used. Default: "glucose-syrup".
* `-v {0,1}`, `--verb {0,1}` : Verbosity of the SAT solver used.
* `-r {0,1}`, `--raw {0,1}` : Print the raw output of the solver (including its statistics) above the decoded result.

### Input

The instance is just two numbers, N and K (K has to be between 1 and N*N). You can either pass them directly with `-n` and `-k`, or put them in a file and pass that with `-i`. The file just contains the two numbers separated by whitespace, for example:

```
8 36
```

### Output

If a still life with at least K live cells exists, the script prints it as N lines of N characters, `*` is a live cell and `.` is a dead one. For example `python3 main.py -n 3 -k 6` can print:

```
.**
*.*
**.
```

If it doesn't exist, the script just prints a message saying so.

The CNF formula is always written into the file given by `-o`. With `-r 1` the whole output of the solver gets printed first aswell, including the statistics.

## Example instances

The instances are in the `instances` folder.

* `small-sat.in`: N=2, K=4. Satisfiable, the only solution is the full 2x2 block - each of the 4 cells has exactly 3 live neighbours so it stays alive, and no cell outside touches more than 2 live cells.
* `small-unsat.in`: N=1, K=1. Unsatisfiable, a single live cell has no live neighbours so it dies.
* `long-sat.in`: N=13, K=90. Satisfiable, takes about 55s on my machine.

## Experiments

I ran the experiments on Apple M4 Pro with 24 GB RAM using glucose-syrup 4.2.1 (which ran on 4 threads), and I always used the maximum K for the given N (for N=13 and 14 I took the known values 90 and 104 and didn't try to prove that more is impossible). Generating the formula is basically instant, under 0.2s even for the biggest ones, so all the time is spent in the solver. Up to N=12 the solution is found within about 3 seconds, and small grids like 8x8 take around a tenth of a second. After that it blows up pretty quickly - N=13 takes about a minute and N=14 already more than 3 minutes, even though the formula is only about 1.5 times bigger than for N=12 (roughly 125 thousand clauses compared to 83 thousand). Showing that K+1 is not possible anymore usually takes longer than finding the solution for K, for N=12 it was about 19s compared to 2.5s. All of this is from single runs and the solver is not deterministic, so the times are only rough.

