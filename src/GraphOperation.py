import networkx as nx
import matplotlib.pyplot as plt
from itertools import product

def enumerate_profiles(num_strategies):
    """Enumerate all global profiles."""
    return list(product(*(range(1, n + 1) for n in num_strategies)))

def draw_directed_graph(edge_lists, num_strategies):
    """
    Function:
        Draw a directed graph from one or more transition matrices and display profiles instead of indices.
    
    Parameters:
    :param edge_lists: list[list[int]], where each element represents a transition relation under one attack scenario (1-based).
    :param num_strategies: list[int], the number of strategies of each player, used to generate profile labels.
    
    Returns:
    :return: None. The graph is displayed directly.
    """

    # Enumerate all profiles with indices starting from 1
    profiles = enumerate_profiles(num_strategies)
    n_nodes = len(profiles)

    # Build the directed graph
    G = nx.DiGraph()

    # Add nodes with profiles as labels
    for i, prof in enumerate(profiles, start=1):
        label = str(prof)
        G.add_node(i, label=label)

    # Add edges from all edge lists
    for edge_list in edge_lists:
        for i, target in enumerate(edge_list):
            if 1 <= target <= n_nodes:
                G.add_edge(i + 1, target)

    # Layout
    pos = nx.shell_layout(G)

    # Draw the graph
    nx.draw(
        G, pos,
        with_labels=True,
        labels={i: G.nodes[i]['label'] for i in G.nodes},
        node_size=1200,
        node_color='lightblue',
        arrowsize=20,
        font_size=10
    )

    plt.title("Directed graph of state transitions under multiple scenarios (nodes are profiles)")
    plt.show()

def find_all_cycles(edge_lists, num_strategies):
    """
    Function:
        Take one or more transition matrices (edge lists), merge them into a multi-outdegree graph,
        find all cycles, and return the profiles corresponding to the nodes in each cycle.
    Parameters:
        edge_lists: list of list[int]
            For example, [[2,1,3], [3,2,1]].
        num_strategies: list[int]
            The number of strategies of each player, used to map nodes to profiles.
    Returns:
        cycles: list of list[tuple]
            Each element is a cycle whose node sequence is represented by profiles.
    """

    if not edge_lists:
        print("No input.")
        return []

    # Enumerate the profiles corresponding to all states
    profiles = enumerate_profiles(num_strategies)
    n = len(profiles)
    combined_graph = [set() for _ in range(n)]

    # Merge multiple transition matrices
    for edge_list in edge_lists:
        for i, target in enumerate(edge_list):
            combined_graph[i].add(target)

    # Convert to list format for DFS
    graph = [list(targets) for targets in combined_graph]

    visited = [0] * n
    path = []
    cycles = []

    def dfs(node):
        visited[node] = 1
        path.append(node + 1)  # Store 1-based node indices

        for next_node in graph[node]:
            next_node -= 1  # Convert to 0-based
            if visited[next_node] == 0:
                dfs(next_node)
            elif visited[next_node] == 1:
                # Found a cycle
                cycle_start = path.index(next_node + 1)
                cycle_nodes = path[cycle_start:]
                # Convert to profiles
                cycle_profiles = [profiles[idx - 1] for idx in cycle_nodes]
                if cycle_profiles not in cycles:
                    cycles.append(cycle_profiles)

        visited[node] = 2
        path.pop()

    for i in range(n):
        if visited[i] == 0:
            dfs(i)

    if not cycles:
        print("No cycles exist in the graph.")
    else:
        print("All cycles represented by profiles:")
        for c in cycles:
            print(c)
    return cycles