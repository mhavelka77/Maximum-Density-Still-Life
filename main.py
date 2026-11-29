import subprocess
from argparse import ArgumentParser

parser = ArgumentParser()

parser.add_argument("-k", "--inputK", default=36, type=int, help=("Minimal number of live cells of the still life solution"))
parser.add_argument("-n", "--inputN", default=8, type=int, help=("Size of the nxn grid"))
parser.add_argument("-o", "--output", default="formula.cnf", type=str, help=("Output file for the DIMACS format (i.e. the CNF formula)."))
parser.add_argument("-s", "--solver", default="glucose-syrup", type=str, help=("The SAT solver to be used."))
parser.add_argument("-v", "--verb", default=1, type=int, choices=range(0,2), help=("Verbosity of the SAT solver used."))


def encode(n, k):

    cnf = [
        [1,2,3],
        [-2,4]
    ] 
    nr_vars = 4
    return (cnf, nr_vars)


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
