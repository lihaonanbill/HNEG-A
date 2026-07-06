"""
This routine checks whether a specified set of initial states in a directed graph converges to a target state set.

Directed graph assumption: every node representing a state has exactly one outgoing edge.


    1. First compute the initial state set and target state set according to the rule.
    2. Then find all cycles because each state converges to a cycle in this graph. The following cases are considered:
        2.1 If all states in all cycles belong to the target set, the condition holds.
        2.2 If some cycles contain states outside the target set, check whether the specified initial states can reach these cycles. If they cannot, the condition holds.

param:




"""
import TransitionMatrixCalculation


def distance(a, b):
    """Define r(a,b) = sum delta(a_i,b_i)."""
    return sum(1 for x, y in zip(a, b) if x != y)

def find_cycles(transition_matrix):
    """
    Find all cycles (limit cycles).
    transition_matrix: list whose elements are next-state indices (1-based).
    Returns: list[list[int]], where each sublist contains the indices in one cycle.
    """
    n = len(transition_matrix)
    visited = [False] * n
    in_stack = [False] * n
    cycles = []

    for start in range(n):
        if visited[start]:
            continue
        path = []
        current = start
        while not visited[current]:
            visited[current] = True
            path.append(current)
            current = transition_matrix[current] - 1  # Convert 1-based to 0-based
            if current in path:  # Found a cycle
                idx = path.index(current)
                cycles.append(path[idx:])
                break

    return cycles

def EspCheck(num_strategies, domain, ESP, TransitionMatrix):
    """
    function：
        Find the maximum mu value

    mechanism:  
        This routine checks whether a specified set of initial states in a directed graph converges to a target state set.

        Directed graph assumption: every node representing a state has exactly one outgoing edge.


            1. First compute the initial state set and target state set according to the rule.
                

            2. Then find all cycles because each state converges to a cycle in this graph. The following cases are considered:
                2.1 If all states in all cycles belong to the target set, the condition holds.
                2.2 If some cycles contain states outside the target set, check whether the specified initial states can reach these cycles. If they cannot, the condition holds.

    param:
        1.num_strategies：list  
        2.domain: list  
        3. ESP: list, a sub-profile on the specified domain.
        4.TransitionMatrix: list
    
    
    return: MaxMu

    """
    all_profiles = TransitionMatrixCalculation.enumerate_profiles(num_strategies)
    n = len(all_profiles)

    # --- Find all cycles ---
    cycles = find_cycles(TransitionMatrix)

    # --- Precompute the path from each state to its limiting cycle ---
    next_state = {i: TransitionMatrix[i] - 1 for i in range(n)}

    def reach_cycle(start):
        """Return the index of the cycle eventually reached from start."""
        seen = set()
        curr = start
        while curr not in seen:
            seen.add(curr)
            curr = next_state[curr]
        # Find the cycle containing curr
        for k, cyc in enumerate(cycles):
            if curr in cyc:
                return k
        return None

    # --- Define the target set ---
    def project(profile):
        """Extract the local profile. The domain is 1-based."""
        return tuple(profile[i - 1] for i in domain)

    target_set = {i for i, prof in enumerate(all_profiles) if project(prof) == tuple(ESP)}

    # --- Compute the maximum mu ---
    n_domain = len(domain)
    max_mu = 0

    for mu in range(n_domain + 1):
        # Step 1: Generate the initial set
        initial_set = {
            i for i, prof in enumerate(all_profiles)
            if distance(project(prof), tuple(ESP)) <= mu
        }

        # Step 2: Check whether all initial states eventually converge to the target set
        ok = True
        for i in initial_set:
            cyc_id = reach_cycle(i)
            if cyc_id is None:
                continue
            cyc = cycles[cyc_id]
            # If any state in this cycle is outside target_set, the check fails
            if not all(s in target_set for s in cyc):
                ok = False
                break

        if ok:
            max_mu = mu
        else:
            break

    return max_mu


if __name__ == "__main__":
    TransitionMatrix = [154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 158, 158, 158, 158, 154, 154, 154, 158, 158, 158, 158, 158, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 158, 158, 158, 158, 154, 154, 154, 158, 158, 158, 158, 158, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 158, 158, 158, 158, 154, 154, 154, 158, 158, 158, 158, 158, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 154, 154, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 158, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 154, 154, 158, 158, 154, 154, 154, 154, 158, 158, 158, 158, 154, 154, 154, 512, 158, 158, 158, 158, 154, 154, 154, 512]
    num_strategies = [2,2,2,2,2,2,2,2,2]
    domain = [1,2,3,4,5,6,7,8,9]
    ESP = [2, 2, 2, 2, 2, 2, 2,2,2]
    EspCheck(num_strategies, domain, ESP, TransitionMatrix)
    print(EspCheck(num_strategies, domain, ESP, TransitionMatrix))




"""
[[2, 4, 6, 8, 12, 12, 16, 16, 6, 8, 6, 8, 16, 16, 16, 16]]
All cycles represented by profiles:
[(2, 2, 2, 2)]

"""