import subprocess
from argparse import ArgumentParser
from itertools import product

parser = ArgumentParser()

parser.add_argument("-k", "--inputK", default=36, type=int, help=("Minimal number of live cells of the still life solution"))
parser.add_argument("-n", "--inputN", default=8, type=int, help=("Size of the nxn grid"))
parser.add_argument("-o", "--output", default="formula.cnf", type=str, help=("Output file for the DIMACS format (i.e. the CNF formula)."))
parser.add_argument("-s", "--solver", default="glucose-syrup", type=str, help=("The SAT solver to be used."))
parser.add_argument("-v", "--verb", default=1, type=int, choices=range(0,2), help=("Verbosity of the SAT solver used."))


map = {
    0: (-1, -1),
    1: (-1, 0),
    2: (-1, 1),
    3: (0, -1),
    4: (0, 1),
    5: (1, -1),
    6: (1, 0),
    7: (1, 1),
}

def encode(n, k):
    # N denotes the size of the grid with shells while n denotes the size of the original grid
    N = n+4

    cnf = []
    for i in range(N):
        for j in range(N):
            # if we are dealing with one of the shell cells, it has to be dead
            if i in [0, 1, N-2, N-1] or j in [0, 1, N-2, N-1]:
                cnf.append([-(i*N+j+1)])

            # if we're not in the very outer shell, apply the rules of still-life
            if i not in [0, N-1] and j not in [0, N-1]:
                for values in product([0, 1], repeat=9):
                    c = values[0]            # the cell itself: 1 = alive, 0 = dead
                    neighbours = values[1:]  # its 8 neighbours
                    m = sum(neighbours)      # how many of them are alive
                    print(c, neighbours, m)




    return cnf, nr_vars


def call_solver(cnf, nr_vars, output_name, solver_name, verbosity):
    with open(output_name, "w") as file:
        file.write(f"p cnf {nr_vars} {len(cnf)}\n")
        for clause in cnf:
            file.write(f"{' '.join(str(lit) for lit in clause)} 0\n")

    return subprocess.run([solver_name, '-model', '-verb=' + str(verbosity) , output_name], stdout=subprocess.PIPE)

def print_result(result):
    for line in result.stdout.decode('utf-8').split('\n'):
        print(line)

    if (result.returncode == 20):
        return
 

if __name__ == "__main__":

    args = parser.parse_args()
    cnf, nr_vars = encode(args.inputN, args.inputK)

    # call the SAT solver and get the result
    result = call_solver(cnf, nr_vars, args.output, args.solver, args.verb)

    # interpret the result and print it in a human-readable format
    print_result(result)
