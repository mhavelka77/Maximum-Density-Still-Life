# Maximum Density Still Life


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
Since this is a constant for every NxN square, we can just enumerate all of those 512 constalations of cells and if some would break the still-life rule, we "ban" it using a conjunction.

This will work except for the edges of the grid, where weirdness could happen with cells beyond the original grid. (Rules of this problem say that we are isolated to this grid, but it is placed in an infinite grid, so we have to consider the cells beyond it aswell.)
Basically this means that all the cells beyond this grid have to stay dead.
To achieve this, I will consider two shells around the NxN grid, thus making the grid (N+4)x(N+4). 
For the inner shell, all the normal rules will apply as for the rest of the normal grid, but additionally, a negated clause will be added for each of the variables, stating they have to start (and thus remain) dead. The very outer shell will only get the negation.

#### Encoding of the number requirement 

The initial naive idea that comes to mind is to simply try to enumerate all possibilities of how >N live cells could exist. This however immediately explodes into astronomical values due the exponential nature of picking a subset out of the set. It also naturally gives a formula in DNF which is not what we aim for.

A better idea is to implement additional counter variables, that for each i,k say if there is at least k live cells in the first i cells.
This can then be elegantly expressed in formulas, because if a certain variable like this for i,k is true, it must mean that either the variable for i-1,k is true, or i-1,k-1 is true and also the k-th cell is alive. 
This gives a nice inductive expression for each of those variables and doesn't scale exponentially.

To simplify development, this counting mechanism is implemented on top of all the variables in the entended N+4 grid (as described above). Correctness is unaffected since the shell variables are guaranteed to remain 0, and it only affects time and space by a factor, doesn't change the complexity.


### Formal description of Encoding

## User documentation

