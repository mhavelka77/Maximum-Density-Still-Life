import subprocess
from argparse import ArgumentParser
from itertools import product

parser = ArgumentParser()

parser.add_argument("-k", "--inputK", default=36, type=int, help=("Minimal number of live cells of the still life solution"))
parser.add_argument("-n", "--inputN", default=8, type=int, help=("Size of the nxn grid"))
parser.add_argument("-i", "--input", default=None, type=str, help=("Instance file containing two numbers, N and K. Overrides -n and -k."))
parser.add_argument("-o", "--output", default="formula.cnf", type=str, help=("Output file for the DIMACS format (i.e. the CNF formula)."))
parser.add_argument("-s", "--solver", default="glucose-syrup", type=str, help=("The SAT solver to be used."))
parser.add_argument("-v", "--verb", default=1, type=int, choices=range(0,2), help=("Verbosity of the SAT solver used."))
parser.add_argument("-r", "--raw", default=0, type=int, choices=range(0,2), help=("Print raw output of the solver above the decoded result"))

def encode(n, k):
    # N denotes the size of the grid with shells while n denotes the size of the original grid
    N = n+4

    cnf = []

    ### RULES OF STILL LIFE
    direction_map = {
        0: (0, 0),
        1: (-1, -1),
        2: (-1, 0),
        3: (-1, 1),
        4: (0, -1),
        5: (0, 1),
        6: (1, -1),
        7: (1, 0),
        8: (1, 1),
    }

    for i in range(N):
        for j in range(N):
            # if we are dealing with one of the shell cells, it has to be dead
            if i in [0, 1, N-2, N-1] or j in [0, 1, N-2, N-1]:
                cnf.append([-(i*N+j+1)])

            # if we're not in the very outer shell, apply the rules of still-life
            if i not in [0, N-1] and j not in [0, N-1]:
                for values in product([0, 1], repeat=9):
                    center = values[0]
                    neighbours = values[1:]
                    live_n = sum(neighbours)

                    # if this particular occurence breaks still-life, ban it
                    if (center and live_n not in [2,3]) or (not center and live_n == 3):
                        rule = []
                        for p in range(len(values)):
                            sign = -1 if values[p] else 1
                            direction = direction_map[p]
                            variable = (i+direction[0])*N + (j+direction[1]) + 1

                            rule.append(sign*variable)
                        cnf.append(rule)

    ### MINIMUM DENSITY RULE 
    M = N*N
    ## translate additional variables to indices (base is M so they don't clash with cell variables)
    def s(i, j):
      return M + (i-1)*k + j

    for i in range(1, M+1):
        for j in range(1, k+1):
            if (i == 1):
                cnf.append([-s(i,j), i])
            else:
                cnf.append([-s(i,j), s(i-1,j), i])
            if not j == 1:
                if i == 1:
                    cnf.append([-s(i,j)])
                else:
                    cnf.append([-s(i,j), s(i-1,j), s(i-1,j-1)])

    cnf.append([s(M, k)])

    return cnf, M + M*k


def call_solver(cnf, nr_vars, args):
    with open(args.output, "w") as file:
        file.write(f"p cnf {nr_vars} {len(cnf)}\n")
        for clause in cnf:
            file.write(f"{' '.join(str(lit) for lit in clause)} 0\n")

    return subprocess.run([args.solver, '-model', '-verb=' + str(args.verb), args.output], stdout=subprocess.PIPE)

def print_result(result, args):
    if args.raw:
        for line in result.stdout.decode('utf-8').split('\n'):
            print(line)

    if result.returncode == 20:
        print("The assignment for your arguments does not exist (if you trust Glucose). K is likely too high.")
        return
    if not result.returncode == 10:
        print("Something went wrong calling Glucose.")
        return

    model = ""
    for line in result.stdout.decode('utf-8').split('\n'):
        if line[:2] == 'v ':
            model = line
    model = [int(x) for x in model.split(' ')[1:-1]]

    N = args.inputN+4
    for i in range(N):
        for j in range(N):
            if i not in [0, 1, N-2, N-1] and j not in [0, 1, N-2, N-1]:
                char = '*' if model[i*N + j]>0 else '.'
                print(char, end='')

        if i not in [0, 1, N-2, N-1]:
            print()


 

def main():
    args = parser.parse_args()

    # an instance file holds the two numbers N and K
    if args.input:
        with open(args.input) as file:
            args.inputN, args.inputK = [int(x) for x in file.read().split()]

    if args.inputK > args.inputN**2 or args.inputK < 1:
        print("Please provide sensible arguments!")
        return

    cnf, nr_vars = encode(args.inputN, args.inputK)

    # call the SAT solver and get the result
    result = call_solver(cnf, nr_vars, args)

    # interpret the result and print it in a human-readable format
    print_result(result, args)

if __name__ == "__main__":
    main()