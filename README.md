
# The Trigger Arc TSP

A Python implementation of the **Trigger Arc Traveling Salesperson Problem (Trigger Arc TSP)** using three algorithmic approaches: Greedy with Backtracking, Genetic Algorithm, and Simulated Annealing.

## 1. Project Overview

The Trigger Arc Traveling Salesperson Problem is a variant of the classical Traveling Salesperson Problem (TSP), defined on a directed graph.

The objective is to find a minimum-cost Hamiltonian cycle that:

- Starts at a designated depot node (node 0).
- Visits every node exactly once.
- Returns to the depot.
- Minimizes the total traversal cost while considering trigger-target relationships between arcs.

### Trigger-Target Relationships

A trigger relation connects a trigger arc to a target arc.

When a trigger arc is traversed, it may change the cost of its associated target arc. The following rules apply:

- A trigger affects a target arc only if the target has not yet been traversed.
- If multiple triggers affect the same target, the most recently traversed applicable trigger determines its updated cost.
- Once a target arc has been traversed, its cost cannot be changed retroactively.

## 2. Implemented Algorithms

The project includes three algorithmic approaches.

### 2.1 Greedy with Backtracking

Constructs a route by prioritizing candidate arcs according to their current costs. Backtracking is used when a selected path cannot be completed into a valid Hamiltonian cycle.

This approach does not guarantee a globally optimal solution.

### 2.2 Genetic Algorithm

Uses a population-based metaheuristic inspired by natural evolution.

The main operations include:

- Random initial population generation.
- Fitness evaluation.
- Tournament selection.
- Crossover.
- Mutation.
- Elitism.

The algorithm evolves a population of candidate routes over multiple generations to search for lower-cost solutions.

### 2.3 Simulated Annealing

Uses a probabilistic search strategy inspired by the physical annealing process.

The algorithm explores neighboring routes and uses a temperature-dependent acceptance probability to sometimes accept worse solutions. This helps it explore the search space and avoid becoming trapped too early in a local optimum.

## 3. Project Structure

```text
The-Trigger-Arc-TSP/
|
|-- instances/
|   |-- test_instance.txt
|   |-- test_instance_5.txt
|   |-- test_instance_6.txt
|
|-- src/
|   |-- __init__.py
|   |-- graph.py
|   |-- parser.py
|   |-- cost_evaluator.py
|   |-- greedy.py
|   |-- genetic_algorithm.py
|   |-- simulated_annealing.py
|   |-- visualization.py
|   |-- main.py
|
|-- tests/
|   |-- __init__.py
|   |-- test_graph.py
|   |-- test_parser.py
|   |-- test_cost_evaluator.py
|   |-- test_greedy.py
|   |-- test_genetic_algorithm.py
|   |-- test_simulated_annealing.py
|   |-- test_visualization.py
|
|-- .gitignore
|-- README.md
|-- requirements.txt
```

Official MESS 2024 benchmark instances are stored locally under `instances/mess2024_benchmarks/` and are excluded from the Git repository.

## 4. Requirements

- Python 3.10 or newer.
- Dependencies listed in `requirements.txt`.

## 5. Installation

Clone the repository:

```bash
git clone https://github.com/melisa829/The-Trigger-Arc-TSP.git
cd The-Trigger-Arc-TSP
```

Create and activate a virtual environment.

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 6. Running the Project

### Run All Algorithms

Execute all implemented algorithms and compare their results:

```bash
python -m src.main instances/test_instance.txt --algorithm all
```

### Run a Specific Algorithm

**Greedy with Backtracking**

```bash
python -m src.main instances/test_instance.txt --algorithm greedy
```

**Genetic Algorithm**

```bash
python -m src.main instances/test_instance.txt --algorithm genetic
```

**Simulated Annealing**

```bash
python -m src.main instances/test_instance.txt --algorithm annealing
```

### Visualize the Graph and Solution Routes

Display the original graph and the solution routes produced by all algorithms:

```bash
python -m src.main instances/test_instance.txt --algorithm all --visualize
```

The visualization includes:

- The original directed graph.
- Nodes and their connections.
- Arc IDs and original costs.
- The depot node highlighted in orange.
- Selected solution routes highlighted in red.
- Other arcs displayed in the background.

### Program Output

The program reports:

- Selected route (arc IDs).
- Total route cost.
- Execution time.
- Recalculated route cost for verification.
- Comparative results when all algorithms are executed.
- All algorithms that achieve the lowest cost in the comparison.

## 7. Input File Format

Each problem instance is stored in a text file.

### Header

The first line contains three values:

```text
number_of_nodes number_of_arcs number_of_trigger_relations
```

### Arc Definitions

Each arc is represented by:

```text
arc_id tail_node head_node cost
```

Where:

- `arc_id` represents the unique identifier of the arc.
- `tail_node` represents the starting node.
- `head_node` represents the destination node.
- `cost` represents the original traversal cost.

### Trigger Relations

The parser supports three trigger relation formats.

**3-field simplified legacy format**

```text
trigger_arc_id target_arc_id new_cost
```

**7-field transitional format**

```text
relation_id trigger_from trigger_to target_arc_id target_from target_to new_cost
```

In this format, the parser identifies the trigger arc using its endpoints. The endpoints must identify exactly one arc.

**8-field official MESS 2024 format**

```text
relation_id trigger_arc_id trigger_from trigger_to target_arc_id target_from target_to new_cost
```

This format explicitly specifies the relation ID, trigger arc ID, trigger endpoints, target arc ID, target endpoints, and updated cost.

Nodes are numbered from `0` to `N-1`, and node `0` is the depot.

Arc IDs must be unique, and trigger relations must reference existing arcs.

## 8. Testing

Run the complete automated test suite:

```bash
python -m unittest discover -s tests -v
```

The test suite covers:

- Graph validation.
- Input parsing.
- Trigger-aware cost evaluation.
- Greedy with Backtracking.
- Genetic Algorithm.
- Simulated Annealing.
- Graph and route visualization.
- Parallel arc preservation and visualization.

The project currently contains **82 automated unit tests**, which have passed in the development test runs.

## 9. Experimental Results

The implementation was evaluated using three synthetic instances and five official MESS 2024 benchmark instances.

### 9.1 Synthetic Instances – Optimal Cost Verification

For the three small synthetic instances, exhaustive enumeration of possible node orders was used to independently verify the optimal costs.

| Instance | Nodes | Arcs | Trigger Relations | Optimal Cost |
|---|---:|---:|---:|---:|
| Test 1 | 4 | 12 | 3 | 29 |
| Test 2 | 5 | 20 | 4 | 46 |
| Test 3 | 6 | 30 | 6 | 49 |

### 9.2 Synthetic Instances – Algorithm Comparison

| Instance | Greedy | Genetic Algorithm | Simulated Annealing |
|---|---:|---:|---:|
| Test 1 | 29 | 29 | 29 |
| Test 2 | 46 | 46 | 46 |
| Test 3 | 54 | 49 | 49 |

For the third synthetic instance, Genetic Algorithm and Simulated Annealing achieved the verified optimal cost, while Greedy with Backtracking produced a higher-cost solution.

### 9.3 Official MESS 2024 Benchmark Results

The following official benchmark instances were tested:

| Instance | Nodes | Arcs | Trigger Relations | Greedy | Genetic Algorithm | Simulated Annealing |
|---|---:|---:|---:|---:|---:|---:|
| grf1 | 20 | 300 | 5,651 | 112.96 | 122.12 | 124.45 |
| grf2 | 20 | 300 | 5,708 | 61.62 | 70.96 | 74.68 |
| grf3 | 20 | 300 | 55,306 | 111.92 | 106.90 | 121.78 |
| grf4 | 20 | 300 | 58,208 | 55.62 | Not tested | Not tested |
| grf5 | 20 | 200 | 1,880 | 124.81 | 128.44 | 130.77 |

All reported algorithm executions produced valid routes, and their calculated costs matched the independently verified route costs.

The benchmark results show that solution quality depends on the instance and the algorithm used. Greedy achieved the lowest cost on four of the five tested instances, while Genetic Algorithm achieved the lowest cost on grf3.

These algorithms are heuristic approaches; the benchmark results do not establish global optimality.

The Genetic Algorithm and Simulated Annealing are stochastic, so their results may vary between executions.

## 10. Performance and Implementation Optimizations

Several implementation optimizations were introduced to improve efficiency:

- Graph indexes are precomputed to provide efficient access to arcs and outgoing edges.
- Trigger relations are indexed by trigger arc to avoid repeatedly scanning all relations.
- Route cost evaluation uses precomputed graph structures.
- The parser reads input files line by line instead of loading all text lines into memory.
- Genetic Algorithm reuses evaluated population costs to avoid unnecessary repeated calculations.
- Simulated Annealing uses graph indexes when generating neighboring routes.

These optimizations are intended to reduce unnecessary computation and memory overhead, especially when processing larger instances.

## 11. Limitations

- Greedy with Backtracking does not guarantee a globally optimal solution.
- Genetic Algorithm and Simulated Annealing are stochastic metaheuristics and do not guarantee an optimal solution.
- Search procedures involving backtracking may require exponential time in the worst case.
- Genetic Algorithm and Simulated Annealing may produce different results across executions because of their randomized operations.
- The official benchmark evaluation covers a representative subset of instances, not the complete MESS 2024 benchmark collection.

## 12. Technologies

The project uses the following technologies and libraries:

- **Python** – Main programming language.
- **NetworkX** – Graph representation and visualization support.
- **Matplotlib** – Graph and route visualization.
- **unittest** – Automated unit testing.

## 13. License

This project was developed for academic purposes.
