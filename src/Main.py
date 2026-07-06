from data.HNEGGenerate import *
from TransitionMatrixCalculation import *

hyper_raw = [
    [1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 1, 3, 4, 8],
    [2, 1, 3, 8, 9],
    [3, 2, 3, 4, 5, 8],
    [4, 2, 3, 5, 8, 9],
    [5, 3, 4, 5, 7, 8],
    [6, 3, 5, 7, 8, 9]
]

# hyper_raw = [
#     [1, 2, 3, 4, 5, 6, 7, 8, 9],
#     [1, 6, 8],
#     [2, 1, 3, 4, 8],
#     [3, 1, 3, 8, 9],
#     [4, 2, 3, 4, 5, 8],
#     [5, 2, 3, 5, 8, 9],
#     [6, 3, 4, 5, 7, 8],
#     [7, 3, 5, 7, 8, 9]
# ]


games, payoffs = build_games_and_payoffs(hyper_raw, game_type=-1)

num_strategies = [2,2,2,2,2,
                  2,2,2,2]

msi = {
        1: {
            "H": 1, # Attacker capability in this region, i.e., the maximum number of players attacked simultaneously
            "region": [7], # Attack region, indicating which players may be attacked
            "Q": -1, # Trigger threshold; an attack may occur only when player payoff exceeds this threshold
            "sigma": 1 # Malicious strategy injected into attacked players
        }
    }


mtt = {
    1: {
        "collective_payoff_threshhold": -1, # Threshold for the sum of payoffs in the monitored region
        "regions": [1,3,4,8], # Monitored region
        "games": {
                'game1': [['1', '3'],
                          ['4', '8']]
                },
        "payoffs": {
                "game1": [
                      
                        [  # payoff for ['1','3']
                            [10, 10],     # 11
                            [4, 0],     # 12
                            [0, 4],     # 21
                            [0, 0]      # 2
                        ],
                        [  # payoff for ['4','8']
                            [10, 10],     # 11
                            [4, 0],     # 12
                            [0, 4],     # 21
                            [0, 0]      # 2
                        ]
                
                ]
                
            }
    },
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




