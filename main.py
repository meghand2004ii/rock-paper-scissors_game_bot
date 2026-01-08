import random
from typing import Dict

from google.adk.agents import Agent

def create_game_state() -> Dict:
    return {
        "round": 1,
        "max_rounds": 3,
        "user_score": 0,
        "bot_score": 0,
        "user_bomb_used": False,
        "bot_bomb_used": False
    }

def validate_move(move: str, user_bomb_used: bool) -> Dict:
    move = move.lower().strip()
    valid_moves = {"rock", "paper", "scissors", "bomb"}
    if move not in valid_moves:
        return {"valid": False, "reason": "Invalid move"}
    if move == "bomb" and user_bomb_used:
        return {"valid": False, "reason": "Bomb already used"}
    return {"valid": True, "move": move}

def resolve_round(user_move: str, bot_bomb_used: bool) -> Dict:
    bot_choices = ["rock", "paper", "scissors"]
    if not bot_bomb_used and random.random() < 0.2:
        bot_move = "bomb"
    else:
        bot_move = random.choice(bot_choices)

    if user_move == bot_move:
        winner = "draw"
    elif user_move == "bomb":
        winner = "user"
    elif bot_move == "bomb":
        winner = "bot"
    else:
        wins = {
            "rock": "scissors",
            "scissors": "paper",
            "paper": "rock"
        }
        winner = "user" if wins[user_move] == bot_move else "bot"
    return {"bot_move": bot_move, "winner": winner}

def update_game_state(
    state: Dict,
    user_move: str,
    bot_move: str,
    winner: str
) -> Dict:
    if user_move == "bomb":
        state["user_bomb_used"] = True
    if bot_move == "bomb":
        state["bot_bomb_used"] = True
    if winner == "user":
        state["user_score"] += 1
    elif winner == "bot":
        state["bot_score"] += 1
    state["round"] += 1
    return state

referee_agent = Agent(
    name="rps_plus_referee",
    tools=[
        validate_move,
        resolve_round,
        update_game_state
    ]
)

def explain_rules():
    print(
        "Rules:\n"
        "1) Best of 3 rounds\n"
        "2) Moves: rock, paper, scissors, bomb (once only)\n"
        "3) Bomb beats all; bomb vs bomb is a draw\n"
        "4) Invalid input wastes the round\n"
    )

def run_game():
    explain_rules()
    state = create_game_state()
    while state["round"] <= state["max_rounds"]:
        print(f"\nRound {state['round']}")
        user_input = input("Your move: ")
        validation = validate_move(user_input, state["user_bomb_used"])
        if not validation["valid"]:
            print(f"Invalid move: {validation['reason']}. Round wasted.")
            state["round"] += 1
            continue
        outcome = resolve_round(validation["move"], state["bot_bomb_used"])
        state = update_game_state(
            state,
            validation["move"],
            outcome["bot_move"],
            outcome["winner"]
        )
        print(f"You played: {validation['move']}")
        print(f"Bot played: {outcome['bot_move']}")
        print(f"Round winner: {outcome['winner']}")

    print("\nFinal Result")
    print(f"User: {state['user_score']} | Bot: {state['bot_score']}")

    if state["user_score"] > state["bot_score"]:
        print("User wins!")
    elif state["bot_score"] > state["user_score"]:
        print("Bot wins!")
    else:
        print("Draw!")

if __name__ == "__main__":
    run_game()
