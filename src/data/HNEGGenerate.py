import random
from itertools import product
from typing import Dict, List, Tuple
import json

def generate_payoff_matrix(num_players: int, game_type: int) -> List[List[float]]:
    """
    Function 1:
    param1: num_players (int), the number of players in the local game, i.e., the hyperedge size.
    param2: game_type (int), the game type.
            -1: public goods game (strategy 1 = cooperation, strategy 2 = defection).
             0: random game, where each player has a random payoff under each profile.
            Other values are not implemented and are treated as random games by default.
    
    Returns:
        payoffs: a 2^num_players by num_players list,
                 where rows are payoff vectors for joint strategy profiles ordered lexicographically.
                 [[...], [...], ...]
    """
    if num_players <= 0:
        raise ValueError("num_players must be positive.")

    # All joint profiles in lexicographic order
    # Each element is a tuple such as (1,1,...,1), (1,1,...,2), ...
    profiles = list(product([1, 2], repeat=num_players))
    payoffs = []

    if game_type == -1:
        # Public Goods Game: r=2, c=1, strategy 1 = cooperation, strategy 2 = defection
        r = 2
        c = 1
        m = num_players

        for prof in profiles:
            k = sum(1 for s in prof if s == 1)  # Number of cooperators
            # group return
            group_return = r * k
            base_share = group_return / m if m > 0 else 0.0

            row = []
            for s_i in prof:
                if s_i == 1:  # Cooperation
                    d_i = base_share - c
                else:         # Defection
                    d_i = base_share
                row.append(round(d_i, 2))
            payoffs.append(row)
    elif game_type == 0:
            # Public Goods Game: r=2, c=1, strategy 1 = cooperation, strategy 2 = defection
            r = 0
            c = 0
            m = num_players

            for prof in profiles:
                k = sum(1 for s in prof if s == 1)  # Number of cooperators
                # group return
                group_return = r * k
                base_share = group_return / m if m > 0 else 0.0

                row = []
                for s_i in prof:
                    if s_i == 1:  # Cooperation
                        d_i = base_share - c
                    else:         # Defection
                        d_i = base_share
                    row.append(round(d_i, 2))
                payoffs.append(row)

    else:
        # Random game: one random payoff for each player under each profile
        # Use the uniform distribution on [0, 1]
        for _prof in profiles:
            row = [round(random.random(), 2) for _ in range(num_players)]
            payoffs.append(row)

    return payoffs



def build_games_and_payoffs(
    hyper_raw: List[List[int]],
    game_type: int
) -> Tuple[Dict[str, List[str]], Dict[str, List[List[float]]]]:
    """
    Function 2:
    param1: hyper_raw
        Format:
        [
            [1, 2, 3, 4, 5, 6, 7, 8, 9],      # Full node set, which can be ignored
            [1, 1, 3, 4, 8],                  # [hyperedge ID, nodes...]
            [2, 1, 3, 8, 9],
            ...
        ]
    param2: game_type (int)
        Same as Function 1: 0 = random, -1 = public goods game for all hyperedges.

    Returns:
        games  : dict, e.g., {'game1': ['1','3','4','8'], ...}
        payoffs: dict, e.g., {'game1': [[...], [...], ...], ...}
    """

    if not hyper_raw or len(hyper_raw) < 2:
        raise ValueError("Invalid hyper_raw format: at least one node-set row and one hyperedge row are required.")

    # The first row is the full node set; it is kept if needed but not used directly
    all_nodes = hyper_raw[0]

    games: Dict[str, List[str]] = {}
    payoffs: Dict[str, List[List[float]]] = {}

    # Starting from the second row, each row is a hyperedge
    for edge_idx, row in enumerate(hyper_raw[1:], start=1):
        if len(row) < 2:
            continue  # Ignore empty hyperedges

        # row[0] is the original hyperedge ID; edge_idx is used as the game index here
        # nodes_in_edge contains the nodes of this hyperedge
        nodes_in_edge = row[1:]
        # Convert to strings to match Example B
        game_nodes = [str(n) for n in nodes_in_edge]

        game_name = f"game{edge_idx}"
        games[game_name] = game_nodes

        # Generate a payoff matrix for this hyperedge
        num_players = len(nodes_in_edge)
        payoff_matrix = generate_payoff_matrix(num_players, game_type)
        payoffs[game_name] = payoff_matrix

    return games, payoffs

def save_games_and_payoffs_json(games, payoffs, output_path="games_and_payoffs.json"):
    """
    Save games and payoffs to a JSON file for later use.
    """
    data = {"games": games, "payoffs": payoffs}
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"JSON file saved to: {output_path}")


if __name__ == "__main__":
    # HNEGGenerate builds the data structures needed for the networked evolutionary game from the extracted hypernetwork



    # hyper_raw = [
    #     [1, 2, 3, 4, 5, 6, 7, 8, 9],
    #     [1, 1, 3, 4, 8],
    #     [2, 1, 3, 8, 9],
    #     [3, 2, 3, 4, 5, 8],
    #     [4, 2, 3, 5, 8, 9],
    #     [5, 3, 4, 5, 7, 8],
    #     [6, 3, 5, 7, 8, 9],
    # ]

    # games, payoffs = build_games_and_payoffs(hyper_raw, game_type=-1)
    # save_games_and_payoffs_json(games, payoffs, "PGG_results.json")
    print(generate_payoff_matrix(num_players = 2, game_type = 0))

    # print(games['game1'])   # ['1', '3', '4', '8'] (4 players)
    # print(len(payoffs['game1']))  # 2^4 = 16 rows
    # print(payoffs['game1'][0])    # Payoffs of the 4 players under profile (1,1,1,1)



