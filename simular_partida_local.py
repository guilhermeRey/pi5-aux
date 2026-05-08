import json

from game_simulator import (
    SETUP_ORDER,
    TEAM_PROFESSORS,
    apply_setup,
    apply_turn,
    build_payload,
    make_board_empty,
    random_valid_player_turn,
    validate_setup,
    validate_turn,
)
from ia_template import escolher_jogada


MAX_TURNS = 200


def run_setup_phase(board, game_id):
    placements_done = {1: 0, 2: 0}

    for idx, team_id in enumerate(SETUP_ORDER):
        professor = TEAM_PROFESSORS[team_id][placements_done[team_id]]
        payload = build_payload(
            board=board,
            team_id=team_id,
            turn_number=0,
            turn_phase="setup_placement",
            professor_to_place=professor,
            game_id=game_id,
        )

        if team_id == 1:
            move = escolher_jogada(payload)
            source = "DEV"
        else:
            row, col = _random_setup_choice(board)
            move = {"row": row, "col": col}
            source = "RANDOM"

        error = validate_setup(board, team_id, professor, move)
        if error:
            loser = team_id
            winner = 2 if team_id == 1 else 1
            return board, winner, loser, f"Setup invalido ({source}): {error}"

        board = apply_setup(board, professor, move)
        placements_done[team_id] += 1
        print(f"setup#{idx + 1} team={team_id} source={source} professor={professor} move={move}")

    return board, None, None, None


def run_match(board, game_id):
    current_team = 1

    for turn_number in range(1, MAX_TURNS + 1):
        payload = build_payload(
            board=board,
            team_id=current_team,
            turn_number=turn_number,
            turn_phase="player_turn",
            game_id=game_id,
        )

        if current_team == 1:
            move = escolher_jogada(payload)
            source = "DEV"
        else:
            move = random_valid_player_turn(payload["board"], payload["your_team"])
            source = "RANDOM"

        error = validate_turn(board, current_team, move)
        if error:
            loser = current_team
            winner = 2 if current_team == 1 else 1
            return board, winner, loser, turn_number, source, move, f"Jogada invalida: {error}"

        board, won = apply_turn(board, move)
        print(f"turn={turn_number:03d} team={current_team} source={source} move={json.dumps(move, ensure_ascii=False)}")

        if won:
            loser = 2 if current_team == 1 else 1
            return board, current_team, loser, turn_number, source, move, "Vitoria por chegar ao nivel 3"

        current_team = 2 if current_team == 1 else 1

    return board, None, None, MAX_TURNS, "", None, "Empate tecnico por limite de turnos"


def _random_setup_choice(board):
    candidates = []
    for r in range(5):
        for c in range(5):
            if board[r][c]["level"] == 0 and board[r][c]["professor"] is None:
                candidates.append((r, c))
    if not candidates:
        raise RuntimeError("Sem celula valida para setup")
    import random

    return random.choice(candidates)


def main():
    game_id = "local-sim-001"
    board = make_board_empty()

    board, winner, loser, reason = run_setup_phase(board, game_id)
    if winner is not None:
        print()
        print(f"FIM NO SETUP: winner_team={winner} loser_team={loser} motivo={reason}")
        return

    board, winner, loser, turn_number, source, move, reason = run_match(board, game_id)

    print()
    print("=== RESULTADO FINAL ===")
    print(f"winner_team: {winner}")
    print(f"loser_team: {loser}")
    print(f"turn_number: {turn_number}")
    print(f"last_source: {source}")
    print(f"reason: {reason}")
    if move is not None:
        print(f"last_move: {json.dumps(move, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
