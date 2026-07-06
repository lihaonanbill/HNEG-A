"""
initial_param:

1. hypergraph structure
2. payoff matrix corresponding to each hyper edge
3. num_strategies

attack_schemes:
MSI
MTT


e.g.
1.
Rules:
    Player IDs in each hyperedge must be sorted in ascending order.

games = {
    'game1': ['1', '2', '3'],
    'game2': ['3', '4'],
    'game3': ['4', '5', '6']
}

2.

Rules:
    For each subgame, profiles in a hyperedge are sorted lexicographically, and each row lists the corresponding player payoffs.
    For example, in 'game2' below, if each player has two strategies, [[a,b],[c,d],[e,f],[g,h]] corresponds to profiles 11, 12, 21, and 22 of players 3 and 4.
    and gives their payoffs.


payoff matrix
payoffs = {
    'game1':
    'game2': [[a,b],[c,d],[e,f],[g,h]],
    'game3': 
}

"""



"""
prompt:
    Write a Python program to compute the next best profile for each profile in the designed hypernetworked evolutionary game.    
    Input: two parameters.
        games,payoffs
    output：
        Output the best profiles.

    1. First define the lexicographic order of player profiles, as illustrated below.
        For example, suppose there are two players and each player has two strategies, denoted by 1 and 2.
        Then [[11],[12],[21],[22]] is the lexicographic representation of all profiles, where [ab] means player 1 chooses strategy a and player 2 chooses strategy b.
    
    2. The best profile is computed as follows.
            First, use games and payoffs to obtain each player's payoff under each profile.
                A player may participate in multiple games, so these payoffs are accumulated.
                The payoffs are stored in a list.
                Using the two-player example, [[a,b],[c,d],[e,f],[g,h]] means that [a,b] are the payoffs when players 1 and 2 both choose strategy 1.
            Then, for each player under each profile, compute the best payoff.
                For player 1 under profile 11, for example,
                keep the other players' strategies fixed,
                    which means player 2 keeps strategy 1 in this example.
                Then compare the payoffs when player 1 chooses different strategies,
                    which here means comparing payoffs a and e.
                Select the strategy with the highest payoff as the player's best strategy under the current profile; if multiple strategies tie, choose the largest strategy value.
                    Here, compare a and e and choose strategy 1 or 2.
                    If a = e, choose 2.
            This yields the next best profile for each profile.
                In this example, the result can be [[ij],[kl],[mn],[op]].

"""


from GraphOperation import *

from itertools import product

from copy import deepcopy

def enumerate_profiles(num_strategies):
    """
    Enumerate all global profiles.
    num_strategies: a list where each element is the number of strategies of the corresponding player.
    """
    profiles = list(product(*(range(1, n+1) for n in num_strategies)))
    return profiles

def get_subgame_payoff(subgame_payoffs, subgame_profile, subgame_players, num_strategies):
    """
    Given a subgame profile, return the payoffs of all players under that profile.
    subgame_players: player IDs involved in the subgame, stored as strings.
    num_strategies: list of numbers of strategies for all players.

    Principle: convert a mixed-radix encoding to a one-dimensional index.

    """
    idx = 0
    base = 1
    for s, p in zip(reversed(subgame_profile), reversed(subgame_players)):
        player_idx = int(p) - 1  # Global player index
        idx += (s - 1) * base
        base *= num_strategies[player_idx]
    return subgame_payoffs[idx]

def calculate_global_payoffs(profile, games, payoffs, num_strategies):
    """
    profile: (s1, s2, s3, ...) represents each player's strategy in a global profile.
    Compute the payoff of each player under the global profile.

    Returns:
    :return: a list whose elements are the payoffs of all players under the current profile.

    """
    player_payoffs = [0 for _ in range(len(num_strategies))]


    """
    Iterate over the hypernetwork.
    For example, the first item may be game_name = 'game1', players = ['1','2','3'].
    """
    for game_name, players in games.items():
        # Extract the sub-profile of this global profile in the subgame
        subgame_profile = tuple(int(profile[int(p) - 1]) for p in players)
        # Retrieve the payoff matrix for this game
        subgame_payoffs = payoffs[game_name]
        # Compute the payoff of each player in this sub-profile
        payoff_for_players = get_subgame_payoff(subgame_payoffs, subgame_profile, players, num_strategies)
        # Accumulate into global payoffs
        """
        i: local player index in the subgame.
        p: global player ID as a string.
        """
        for i, p in enumerate(players):
            player_payoffs[int(p) - 1] += payoff_for_players[i]
    return player_payoffs

def find_next_best_profile(profile, games, payoffs, num_strategies):
    """
    Function description:
    Apply the MBRA rule to each global profile.

    Parameters:
    :param profile: a tuple of the form (x_1,x_2,...,x_n) representing a profile. Other parameters are passed from 
    get_transition_matrix().

    Returns:
    :return: description of the return value, including type and meaning.
        A tuple such as (1,2) represents a global profile of a two-player game.
    """



    """
    Compute the next best profile for a given profile.
    The profile is represented as a tuple.
    """
    current_payoffs = calculate_global_payoffs(profile, games, payoffs, num_strategies)
    new_profile = list(profile)
    
    for player in range(len(num_strategies)):
        best_strategy = profile[player]
        best_payoff = current_payoffs[player]
        
        # Try changing this player's strategy
        for s in range(1, num_strategies[player] + 1):
            if s == profile[player]:
                continue  # Current strategy
            # Construct a new profile
            test_profile = list(profile)
            test_profile[player] = s
            test_payoffs = calculate_global_payoffs(test_profile, games, payoffs, num_strategies)
            
            if test_payoffs[player] > best_payoff:
                best_payoff = test_payoffs[player]
                best_strategy = s
            elif test_payoffs[player] == best_payoff:
                best_strategy = max(best_strategy, s)
                
        new_profile[player] = best_strategy
        
    return tuple(new_profile)

def find_next_best_profile_under_msi(profile, games, payoffs, num_strategies, msi):
    """
    Function description:
        Goal:
        
        Return the next transition profile under an MSI attack.
        Implementation:
        First compute payoffs with calculate_global_payoffs().
            1. For all players in MSI-monitored regions, compute the next strategy according to the MSI attack mechanism.
            2. For players outside MSI-monitored regions, update strategies by MBRA as in find_next_best_profile.

    Parameters:
    :param profile: see find_next_best_profile().

    Returns:
    :return: description of the return value, including type and meaning.
        A tuple such as (1,2) represents a global profile of a two-player game.
    """



    """
    Compute the next best profile for a given profile.
    The profile is represented as a tuple.
    """
    # 1. Compute each player's payoff based on the current profile
    current_payoffs = calculate_global_payoffs(profile, games, payoffs, num_strategies)

    # 2. Compute injected players (0-based index -> sigma)
    forced_updates = {}

    # Iterate over all defined MSI entries; order is deterministic and no conflict occurs under non-overlap
    for attacker in sorted(msi.keys()):
        info = msi[attacker]
        H_p = info.get("H", 0)
        members = info.get("region", [])  # list of 1-based player ids
        Q = info.get("Q", float("inf"))
        sigma = info.get("sigma", None)

        # Candidates: members satisfying payoff > Q
        candidates = [p for p in members if current_payoffs[int(p) - 1] > Q]

        if not candidates:
            continue

        # Select at most H_p players, preferring smaller indices
        if len(candidates) <= H_p:
            selected = sorted(candidates)
        else:
            selected = sorted(candidates)[:H_p]

        # Directly set these players to sigma at t+1; regions do not overlap, so no conflict check is needed
        for p in selected:
            forced_updates[int(p) - 1] = sigma

    # 3. Construct the new profile, defaulting to the current strategies
    new_profile = list(profile)

    # 4. Set injected players to the corresponding sigma
    for p_idx0, sigma in forced_updates.items():
        if sigma is not None:
            new_profile[p_idx0] = sigma

    # 5. For non-injected players, choose the next strategy by MBRA based on the current profile
    num_players = len(num_strategies)
    for player in range(num_players):
        if player in forced_updates:
            continue  # Already injected; skip

        best_strategy = profile[player]
        best_payoff = current_payoffs[player]

        for s in range(1, num_strategies[player] + 1):
            if s == profile[player]:
                continue
            test_profile = list(profile)
            test_profile[player] = s
            test_payoffs = calculate_global_payoffs(tuple(test_profile), games, payoffs, num_strategies)

            if test_payoffs[player] > best_payoff:
                best_payoff = test_payoffs[player]
                best_strategy = s
            elif test_payoffs[player] == best_payoff:
                best_strategy = max(best_strategy, s)

        new_profile[player] = best_strategy

    return tuple(new_profile)

def find_next_best_profile_under_mtt(profile, games, payoffs, num_strategies, new_games, new_payoffs, mtt):
    """
    Function description:
        Compute the next profile under MTT with synchronous updating:
        1) Compute each player's current payoff using the original network.
        2) For each MTT region, trigger the region if the sum of player payoffs in the region exceeds its threshold.
        3) Players in triggered regions apply MBRA on the new network; players outside all triggered regions apply MBRA on the original network.
        4) Ties are still broken by choosing the larger strategy index.

    Parameters:
      profile: current profile, represented as a tuple with 1-based strategy indices.
      games/payoffs: original network.
      num_strategies: list of numbers of strategies for all players.
      new_games/new_payoffs: network already tampered according to MTT rules.
      mtt: MTT rules used to obtain regions and collective_payoff_threshhold.

    Returns:
    :return: description of the return value, including type and meaning.
        A tuple such as (1,2) represents a global profile of a two-player game.
    """



    """
    Compute the next best profile for a given profile.
    The profile is represented as a tuple.
    
    """
    n_players = len(num_strategies)
    # 1) Baseline payoffs on the original network for threshold checks and non-attacked players' MBRA baseline
    current_payoffs_orig = calculate_global_payoffs(profile, games, payoffs, num_strategies)

    # 2) Determine which regions are triggered; under non-overlap, taking the union is sufficient
    attacked_players = set()
    for rid, info in mtt.items():
        region_players = info.get("regions", [])
        thresh = info.get("collective_payoff_threshhold", float("inf"))
        # Region player IDs are 1-based
        total_region_payoff = sum(current_payoffs_orig[p - 1] for p in region_players)
        if total_region_payoff > thresh:
            attacked_players.update(p - 1 for p in region_players)  # Convert to 0-based

    # 3) If attacked players exist, prepare baseline payoffs on the new network to reduce repeated computation
    current_payoffs_new = None
    if attacked_players:
        current_payoffs_new = calculate_global_payoffs(profile, new_games, new_payoffs, num_strategies)

    # 4) Apply MBRA to each player: attacked players use the new network and others use the original network
    new_profile = list(profile)

    for player in range(n_players):
        if player in attacked_players:
            # MBRA on the new network
            best_strategy = profile[player]
            best_payoff = current_payoffs_new[player]

            for s in range(1, num_strategies[player] + 1):
                if s == profile[player]:
                    continue
                test_profile = list(profile)
                test_profile[player] = s
                test_payoffs = calculate_global_payoffs(test_profile, new_games, new_payoffs, num_strategies)
                if test_payoffs[player] > best_payoff:
                    best_payoff = test_payoffs[player]
                    best_strategy = s
                elif test_payoffs[player] == best_payoff:
                    best_strategy = max(best_strategy, s)

            new_profile[player] = best_strategy
        else:
            # MBRA on the original network
            best_strategy = profile[player]
            best_payoff = current_payoffs_orig[player]

            for s in range(1, num_strategies[player] + 1):
                if s == profile[player]:
                    continue
                test_profile = list(profile)
                test_profile[player] = s
                test_payoffs = calculate_global_payoffs(test_profile, games, payoffs, num_strategies)
                if test_payoffs[player] > best_payoff:
                    best_payoff = test_payoffs[player]
                    best_strategy = s
                elif test_payoffs[player] == best_payoff:
                    best_strategy = max(best_strategy, s)

            new_profile[player] = best_strategy

    return tuple(new_profile)



def apply_mtt_changes(games, payoffs, mtt):
    """
    Apply all MTT rules to the network at once (Option 1), and return the tampered new_games and new_payoffs.

    Convention for Option 1:
      - The value of mtt[k]["games"][gname] is either a single hyperedge, e.g., ['1','2'],
        or a list of hyperedges, e.g., [['1','2'], ['2','3']], meaning that the original gname is split into multiple sub-hyperedges.
      - For the split format, mtt[k]["payoffs"][gname] should be a list of the same length; if a single matrix or None is provided, it is reused for each sub-hyperedge.

    Naming:
      - When splitting, delete the original gname and add gname_rid{k}_split{idx} to avoid conflicts with other rules.
    """
    new_games = deepcopy(games)
    new_payoffs = deepcopy(payoffs)

    def _merge_one_info(mod_games, mod_payoffs, info, rid):
        for gname, gval in info.get("games", {}).items():
            # Split format: a list whose first element is also a list/tuple
            if isinstance(gval, list) and len(gval) > 0 and isinstance(gval[0], (list, tuple)):
                # Delete the original gname if it exists
                if gname in mod_games:
                    del mod_games[gname]
                if gname in mod_payoffs:
                    del mod_payoffs[gname]

                pay_for_gname = info.get("payoffs", {}).get(gname, None)

                # Add the split sub-hyperedges
                for idx, subedge in enumerate(gval):
                    new_name = f"{gname}_rid{rid}_split{idx}"
                    mod_games[new_name] = list(subedge)

                    # Corresponding payoff
                    if isinstance(pay_for_gname, list):
                        mod_payoffs[new_name] = pay_for_gname[idx] if idx < len(pay_for_gname) else None
                    else:
                        mod_payoffs[new_name] = pay_for_gname
            else:
                # Overwrite/add the original gname
                mod_games[gname] = list(gval)
                if gname in info.get("payoffs", {}):
                    mod_payoffs[gname] = info["payoffs"][gname]
        return mod_games, mod_payoffs

    for rid in sorted(mtt.keys()):
        info = mtt[rid]
        new_games, new_payoffs = _merge_one_info(new_games, new_payoffs, info, rid)

    return new_games, new_payoffs

# num_startegies is a list such as [2,2,3], indicating the number of strategies for each player
def get_transition_matrix(games, payoffs, num_strategies):
    """
    Function:
        Construct the state transition matrix under synchronous updating.
    
    Parameters:
    :param games: dict describing the hypernetwork topology.
    :param payoffs: dict of payoff matrices.
    :param num_strategies: list of numbers of strategies for all players.
    
    Returns:
    :return: list of profile indices reached in the next step.
    """


    # all_profiles has a form such as [(1,1),(1,2),(2,1),(2,2)] and lists concrete profiles based on the number of players and strategies.
    all_profiles = enumerate_profiles(num_strategies)
    profile_to_index = { profile: idx+1 for idx, profile in enumerate(all_profiles) }  # 1-based
    next_profile_list = []

    for profile in all_profiles:
        # next_profile is a tuple
        next_profile = find_next_best_profile(profile, games, payoffs, num_strategies)
        index_of_next = profile_to_index[next_profile]
        next_profile_list.append(index_of_next)

    return next_profile_list

"""
The following notes consider how to add MSI and MTT on top of the original TransitionMatrix.
    The evolutionary process is a state transition at the profile level and a strategy change at each player level from one time step to the next.
    The modeling question is whether an attack at time t should appear at t+1 or t+2.
    Equation (4) in the manuscript makes clear that it appears at t+1.
    Therefore, modifying the original no-attack transition matrix is the right direction, although direct replacement is not sufficient.

    The remaining question is whether to compute L^i_j or L^i.

    In this version, L^i is computed directly, which introduces some redundancy because profiles are decomposed into strategies during merging.

    According to Eq. (4), there are three possible strategy choices under the current profile, and only one can be selected, although some choices may lead to the same strategy.
    Each player chooses the next strategy based on the current profile; one player's decision does not affect the other players during this decision step.
        Thus, when TransitionMatrixUnderMsi is generated, attacked players follow the specified strategy and all other players update by MBRA.
        Similarly, when TransitionMatrixUnderMtt is generated, attacked players follow the specified strategy and all other players update by MBRA.

    Therefore, compute the three transition matrices first, then use merge_profile() to merge the three profiles in each column into one profile.

    The next task is to complete these three functions.

    Another issue is that MSI occurs in real time. get_transition_matrix_under_msi() should be fine, although some states may be reachable only initially and not during evolution.

    However, MTT is permanent. If get_transition_matrix_under_mtt() computes a transition matrix after topology replacement,
    then merging cannot be done by simply comparing differences; it must also consider whether the monitored region's payoff reaches the threshold.
    After the threshold is reached, the next profile of the attacked profile must be computed according to TransitionMatrixUnderMtt.
    From the state-transition-graph perspective, once a certain state is reached, the subsequent trajectory follows another transition graph.
    Thus, for a profile, even if the attack condition appears not to be met, the post-attack trajectory may still need to be used.
    Merging this type of attack is more complicated: one solution is to find the first state where the attack occurs and then replace all downstream states in the original trajectory with states from the new trajectory, which is labor intensive.
    Alternatively, topology tampering can be modeled as occurring only during the attack and recovering afterward, which is easier to model.


"""
# For MSI
def get_transition_matrix_under_msi(games, payoffs, num_strategies, msi):
    """
    Function:
        Goal: return the transition matrix under an MSI attack.
        Implementation: replace find_next_best_profile() in get_transition_matrix() with find_next_best_profile_under_msi().
    
    Parameters:
    :param games: dict describing the hypernetwork topology.
    :param payoffs: dict of payoff matrices.
    :param num_strategies: list of numbers of strategies for all players.
    :param msi: Dict[int, Dict[str, Any]] containing attack parameters for each group: monitored region, payoff threshold, attack capability, and injected strategy.
    
    Returns:
    :return list: TransitionMatrixUnderMsi
    """
    all_profiles = enumerate_profiles(num_strategies)
    profile_to_index = { profile: idx+1 for idx, profile in enumerate(all_profiles) }  # 1-based
    next_profile_list = []

    for profile in all_profiles:
        next_profile = find_next_best_profile_under_msi(profile, games, payoffs, num_strategies, msi)
        index_of_next = profile_to_index[next_profile]
        next_profile_list.append(index_of_next)

    return next_profile_list


def get_transition_matrix_under_mtt(games, payoffs, num_strategies, mtt):
    """
    Function:
        Construct state transitions under MTT as an index list, 1-based and consistent with get_transition_matrix:
      - First tamper the network according to MTT rules to obtain new_games/new_payoffs without threshold checks.
      - Iterate over each profile; inside find_next_best_profile_under_mtt,
        use original-network payoffs to determine whether regions are triggered, then synchronously update by MBRA using the new network inside regions and the original network outside regions.
      - Map next_profile to its 1-based index.
            


            
    
    Parameters:
    :param games: dict describing the hypernetwork topology.
    :param payoffs: dict of payoff matrices.
    :param num_strategies: list of numbers of strategies for all players.
    :param mtt: 
    
    Returns:
    :return  list: TransitionMatrixUnderMtt
    """

    # Preprocess: obtain the tampered network once
    new_games, new_payoffs = apply_mtt_changes(games, payoffs, mtt)

    # Enumerate all profiles
    all_profiles = enumerate_profiles(num_strategies)
    profile_to_index = {profile: idx + 1 for idx, profile in enumerate(all_profiles)}  # 1-based
    next_profile_list = []

    # Compute the next step for each profile
    for profile in all_profiles:
        next_profile = find_next_best_profile_under_mtt(
            profile, games, payoffs, num_strategies, new_games, new_payoffs, mtt
        )
        next_index = profile_to_index[next_profile]
        next_profile_list.append(next_index)

    return next_profile_list

def merge_profile(TransitionMatrix, TransitionMatrixUnderMsi, TransitionMatrixUnderMtt,num_strategies):
    """
    Function:
        Merge TransitionMatrixUnderMsi, TransitionMatrixUnderMtt, and TransitionMatrix.
        First convert indices at the same position to concrete profiles, then compare each player's strategies. Since attack regions do not overlap, at most one of the three strategies differs.
            1. If two strategies are the same and one differs, choose the different strategy.
            2. In all other cases, the strategies are the same, so choose that common strategy.
        
    
    Parameters:
    :param TransitionMatrixUnderMsi: transition matrix under MSI only.
    :param TransitionMatrixUnderTamperedTpo: transition matrix under MTT only.
    :param TransitionMatrix: 
        
    
    Returns:
    :return: TransitionMatrix
    """
    ALL_PROFILES = enumerate_profiles(num_strategies)

    try:
        all_profiles = ALL_PROFILES  # The caller is expected to have set ALL_PROFILES = enumerate_profiles(num_strategies)
    except NameError:
        raise ValueError("ALL_PROFILES is undefined. Please set ALL_PROFILES = enumerate_profiles(num_strategies) first.")

    n = len(all_profiles)
    if not (len(TransitionMatrixUnderMsi) == len(TransitionMatrixUnderMtt) == len(TransitionMatrix) == n):
        raise ValueError("The three transition matrices must have the same length as ALL_PROFILES.")

    # Build the profile -> 1-based index mapping so merged profiles can be mapped back to indices
    profile_to_index = {profile: idx + 1 for idx, profile in enumerate(all_profiles)}

    merged_next_indices = []

    for i in range(n):
        # 1) Map each next-state index (1-based) to the corresponding profile
        idx_msi = TransitionMatrixUnderMsi[i]
        idx_mtt = TransitionMatrixUnderMtt[i]
        idx_base = TransitionMatrix[i]

        prof_msi  = all_profiles[idx_msi - 1]
        prof_mtt  = all_profiles[idx_mtt - 1]
        prof_base = all_profiles[idx_base - 1]

        # 2) Merge player by player
        merged = []
        num_players = len(prof_base)
        for p in range(num_players):
            a, b, c = prof_msi[p], prof_mtt[p], prof_base[p]

            # Count occurrences of each strategy value
            # Under the non-overlap assumption, at most one player position has the two-same-one-different case
            if a == b == c:
                # If all three are the same, use this strategy directly
                merged.append(a)
            else:
                # In the two-same-one-different case, choose the different one
                # (a,b) are the same and differ from c -> choose c
                if a == b and a != c:
                    merged.append(c)
                # (a,c) are the same and differ from b -> choose b
                elif a == c and a != b:
                    merged.append(b)
                # (b,c) are the same and differ from a -> choose a
                elif b == c and b != a:
                    merged.append(a)
                else:
                    # Under the non-overlap assumption, all-three-different or multiple simultaneous differences should not occur
                    # For robustness, fall back to the base value here; this could also be changed to raise an error
                    merged.append(c)

        merged_profile = tuple(merged)

        # 3) Map back to 1-based indices
        next_idx = profile_to_index.get(merged_profile)
        if next_idx is None:
            # If the merged profile is not in ALL_PROFILES, which should not happen, conservatively fall back to the base next index
            next_idx = idx_base

        merged_next_indices.append(next_idx)

    return merged_next_indices
    
def merge_profile_overlapped(TransitionMatrix, TransitionMatrixUnderMsi, TransitionMatrixUnderMtt, num_strategies):
    """
    Function:
        Merge TransitionMatrixUnderMsi, TransitionMatrixUnderMtt, and TransitionMatrix.
        If the same player is attacked by both MSI and MTT, the MSI strategy has higher priority.
        
        Logic:
          - Convert the 1-based indices of the three matrices to concrete profiles.
          - If all three are identical, use the common value directly.
          - If differences occur:
              Prefer the MSI strategy.
              If MSI equals base but differs from MTT, choose MSI.
              If MSI differs from base and equals MTT, still choose MSI.
              If MSI, MTT, and base are all different, still choose MSI.
          - If neither MSI nor MTT changes the strategy, fall back to base.
    """

    all_profiles = enumerate_profiles(num_strategies)
    n = len(all_profiles)

    if not (len(TransitionMatrixUnderMsi) == len(TransitionMatrixUnderMtt) == len(TransitionMatrix) == n):
        raise ValueError("The three transition matrices must have the same length as ALL_PROFILES.")

    # Build the profile -> index mapping
    profile_to_index = {profile: idx + 1 for idx, profile in enumerate(all_profiles)}
    merged_next_indices = []

    for i in range(n):
        # Profiles corresponding to the next-state indices under the three matrices
        prof_base = all_profiles[TransitionMatrix[i] - 1]
        prof_msi  = all_profiles[TransitionMatrixUnderMsi[i] - 1]
        prof_mtt  = all_profiles[TransitionMatrixUnderMtt[i] - 1]

        merged = []
        num_players = len(prof_base)

        for p in range(num_players):
            s_base = prof_base[p]
            s_msi  = prof_msi[p]
            s_mtt  = prof_mtt[p]

            # Priority rule: MSI > MTT > BASE
            if s_msi != s_base:
                # If MSI changed this player, prefer the MSI strategy
                merged.append(s_msi)
            elif s_mtt != s_base:
                # Otherwise, if only MTT changed this player, use the MTT strategy
                merged.append(s_mtt)
            else:
                # If neither changed the player, use the base strategy
                merged.append(s_base)

        merged_profile = tuple(merged)
        next_idx = profile_to_index.get(merged_profile, TransitionMatrix[i])
        merged_next_indices.append(next_idx)

    return merged_next_indices




if __name__ == "__main__":
    # Hypernetwork topology
    games = {
    'game1': ['1', '2', '3'],
    'game2': ['3', '4'],
    'game3': ['4', '5'],
    'game4': ['3', '5'],
    'game5': ['5', '6', '7']
    }
    
    # Fill in the actual payoff values here
    payoffs = {
        'game1': # This is a public goods game
                [
            [1, 1, 1],       # CCC
            [0.33, 0.33, 1.33], # CCN
            [0.33, 1.33, 0.33], # CNC
            [-0.33, 0.67, 0.67],# CNN
            [1.33, 0.33, 0.33], # NCC
            [0.67, -0.33, 0.67],# NCN
            [0.67, 0.67, -0.33],# NNC
            [0, 0, 0]           # NNN
        ],
        'game2': [
            [4, 4],     # 11
            [4, 0],     # 12
            [0, 4],     # 21
            [10, 10]      # 22
        ],
        'game3': [
            [4, 4],     # 11
            [4, 0],     # 12
            [0, 4],     # 21
            [10, 10]      # 22
        ],
        'game4': [
            [4, 4],     # 11
            [4, 0],     # 12
            [0, 4],     # 21
            [10, 10]      # 22
        ],
        'game5': # This is a public goods game
                [
            [1, 1, 1],       # CCC
            [0.33, 0.33, 1.33], # CCN
            [0.33, 1.33, 0.33], # CNC
            [-0.33, 0.67, 0.67],# CNN
            [1.33, 0.33, 0.33], # NCC
            [0.67, -0.33, 0.67],# NCN
            [0.67, 0.67, -0.33],# NNC
            [0, 0, 0]           # NNN
        ],
    }
    num_strategies = [2,2,2,2,2,2,2]

    # Data structure for MSI attacks in a network
    """
    msi: Dict[int, Dict[str, Any]] = {
    p: {
        "H": int,                     # H_p: attack capability shared by attack p
        "regions": [                  # List of monitored regions, one dict per region
            {
                "members": List[int]  # Player IDs, or node IDs, in the region; represented by a list or set
                "Q": float            # Threshold Q_p^ell
                "sigma": Any         # Injected strategy sigma_p^ell, which can be int, tuple, str, etc.
            },
        ]
    },
    ...
    }
    """
    # Example: player 4 is monitored, payoff threshold is 10, malicious strategy is 2, and at most one player in the monitored region is attacked
    """
    msi represents multiple MSI attack regions within a network. These regions do not overlap, and each region has four corresponding parameters.
    
    """
    msi = {
        1: {
            "H": 1, # Attacker capability in this region, i.e., the maximum number of players attacked simultaneously
            "region": [3], # Attack region, indicating which players may be attacked
            "Q": 100, # Trigger threshold; an attack may occur only when player payoff exceeds this threshold
            "sigma": 2 # Malicious strategy injected into attacked players
        }
    }

    # MTT attack regions do not overlap
    """
    mtt represents multiple MTT attack regions within a network. These regions do not overlap, and each region has four corresponding parameters.
    """
    mtt = {
        1: {
            "collective_payoff_threshhold": 100, # Threshold for the sum of payoffs in the monitored region
            "regions": [1,2,3], # Monitored region
            "games": {
                    'game1': [['1', '2'],
                              ['2', '3']]
                    },
            "payoffs": {
                    "game1": [
                        [  # payoff for ['1','2']
                            [3, 3],     # 11
                            [0, 5],     # 12
                            [5, 0],     # 21
                            [1, 1]      # 22
                        ],
                        [  # payoff for ['2','3']
                            [3, 3],     # 11
                            [0, 5],     # 12
                            [5, 0],     # 21
                            [1, 1]      # 22
                        ]
                    ]
                   
                }
        }
    }




    TransitionMatrix = merge_profile_overlapped(get_transition_matrix(games, payoffs, num_strategies), 
                                     get_transition_matrix_under_msi(games, payoffs, num_strategies, msi),
                                     get_transition_matrix_under_mtt(games, payoffs, num_strategies, mtt),
                                     num_strategies
                                     )
    
    # TransitionMatrix  = get_transition_matrix(games, payoffs, num_strategies)

    

    temp= []
    temp.append(TransitionMatrix)
    TransitionMatrix = temp
    # draw_directed_graph(TransitionMatrix, num_strategies)

    print(TransitionMatrix)

    find_all_cycles(TransitionMatrix, num_strategies)

    # predecessors = find_predecessors([16],TransitionMatrix)
    # print(predecessors)
    # print(find_max_mus([16], predecessors, num_strategies))



"""
The following are payoff matrices for two-player and three-player public goods games, where each player contributes at most 1 and the multiplier is r=2.
    Let 1 = C (cooperation) and 2 = N.
game1->1,game2->2,game3->1
    
1.
[
    [1, 1, 1],       # CCC
    [0.33, 0.33, 1.33], # CCN
    [0.33, 1.33, 0.33], # CNC
    [1.33, 0.33, 0.33], # NCC
    [-0.33, 0.67, 0.67],# CNN
    [0.67, -0.33, 0.67],# NCN
    [0.67, 0.67, -0.33],# NNC
    [0, 0, 0]           # NNN
]

2.
[
    [1, 1],     # CC
    [0, 1],     # CN
    [1, 0],     # NC
    [0, 0]      # NN
]

[28, 32, 32, 28, 28, 32, 32, 28, 60, 64, 64, 60, 60, 64, 64, 60, 60, 64, 64, 60, 60, 64, 64, 60, 28, 32, 32, 28, 28, 32, 32, 28, 28, 32, 32, 28, 28, 32, 32, 28, 60, 64, 64, 60, 60, 64, 64, 60, 60, 64, 64, 60, 60, 64, 64, 60, 28, 32, 32, 28, 28, 32, 32, 28]


"""


"""
All other settings remain unchanged; only the two-player game is changed to


[
    [1, 1],     # CC
    [0, 1],     # CN
    [1, 0],     # NC
    [4, 4]      # NN
]

[28, 32, 32, 28, 28, 32, 32, 28, 64, 64, 64, 64, 64, 64, 64, 64, 60, 64, 64, 60, 60, 64, 64, 60, 32, 32, 32, 32, 32, 32, 32, 32, 28, 32, 32, 28, 28, 32, 32, 28, 64, 64, 64, 64, 64, 64, 64, 64, 60, 64, 64, 60, 60, 64, 64, 60, 32, 32, 32, 32, 32, 32, 32, 32]


"""





"""
[52, 52, 52, 52, 60, 60, 60, 60, 56, 56, 56, 56, 64, 64, 64, 64, 52, 52, 52, 52, 60, 60, 60, 60, 56, 56, 56, 56, 64, 64, 64, 64, 52, 52, 52, 52, 60, 60, 60, 60, 56, 56, 56, 56, 64, 64, 64, 64, 52, 52, 52, 52, 60, 60, 60, 60, 56, 56, 56, 56, 64, 64, 64, 64]
All cycles:
[52]
[60, 56]
[64]

games = {
    'game1': ['1', '2', '3'],
    'game2': ['3', '4'],
    'game3': ['4', '5', '6'],
    }
    
    # Fill in the actual payoff values here
    payoffs = {
        'game1': 
                [
            [1, 1, 1],       # CCC
            [0.33, 0.33, 1.33], # CCN
            [0.33, 8, 0.33], # CNC
            [1.33, 0.33, 0.33], # NCC
            [3, 0.67, 0.67],# CNN
            [0.67, -0.33, 0.67],# NCN
            [0.67, 6, -0.33],# NNC
            [6, 8, 3]           # NNN
        ],
        'game2': [
            [4, 4],     # 11
            [4, 0],     # 12
            [0, 4],     # 21
            [10, 10]      # 22
        ],
        'game3':[
            [1, 1, 1],       # CCC
            [0.33, 0.33, 1.33], # CCN
            [0.33, 1.33, 0.33], # CNC
            [1.33, 0.33, 0.33], # NCC
            [-0.33, 0.67, 0.67],# CNN
            [0.67, -0.33, 0.67],# NCN
            [0.67, 0.67, -0.33],# NNC
            [0, 0, 0]           # NNN
        ]
    }
"""



"""
[5, 7, 14, 16, 13, 15, 6, 8, 5, 7, 14, 16, 13, 15, 6, 8]
All cycles:
[13]
[6, 15]
[8]

num_strategies = [2,2,2,2]

games = {
    'game1': ['1', '2', '3'],
    'game2': ['3', '4']
    }
    
    # Fill in the actual payoff values here
    payoffs = {
        'game1': 
                [
            [1, 1, 1],       # CCC
            [0.33, 0.33, 1.33], # CCN
            [0.33, 1.33, 0.33], # CNC
            [1.33, 0.33, 0.33], # NCC
            [-0.33, 0.67, 0.67],# CNN
            [0.67, -0.33, 0.67],# NCN
            [0.67, 0.67, -0.33],# NNC
            [0, 0, 0]           # NNN
        ],
        'game2': [
            [4, 4],     # 11
            [4, 0],     # 12
            [0, 4],     # 21
            [10, 10]      # 22
        ]
    }


"""