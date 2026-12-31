from collections import deque
from copy import deepcopy


WINNING_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def verify(namespace):
    Game = namespace["TicTacToe"]
    Player = namespace["Player"]
    Result = namespace["Result"]

    game = Game()
    assert game.current is Player.X
    initial = deepcopy(game.__dict__)
    for row, col in [(-1, 0), (0, -1), (3, 0), (0, 3), (3, 3)]:
        assert game.move(row, col) is Result.REJECTED
        assert game.__dict__ == initial

    assert game.move(1, 1) is Result.MOVED
    assert game.current is Player.O
    after_move = deepcopy(game.__dict__)
    assert game.move(1, 1) is Result.REJECTED
    assert game.__dict__ == after_move

    # Compare every reachable nonterminal board against a line-scanning oracle.
    pending = deque([Game()])
    seen = {tuple(pending[0].board)}
    wins = set()
    found_draw = False
    found_ninth_move_win = False
    while pending:
        game = pending.popleft()
        mark = game.current.value
        for index, cell in enumerate(game.board):
            if cell:
                continue
            candidate = deepcopy(game)
            board = list(game.board)
            board[index] = mark
            completed = [
                line for line in WINNING_LINES if all(board[i] == mark for i in line)
            ]
            expected = (
                Result.WON if completed else Result.DRAW if all(board) else Result.MOVED
            )
            assert candidate.move(index // 3, index % 3) is expected
            assert candidate.board == board
            assert candidate.moves_made == sum(cell != 0 for cell in board)
            assert candidate.row_count == [
                sum(board[row * 3 : row * 3 + 3]) for row in range(3)
            ]
            assert candidate.col_count == [sum(board[col::3]) for col in range(3)]
            assert candidate.diag_count == [
                sum(board[i] for i in (0, 4, 8)),
                sum(board[i] for i in (2, 4, 6)),
            ]

            if expected is Result.MOVED:
                assert not candidate.game_over
                assert candidate.current is (
                    Player.O if game.current is Player.X else Player.X
                )
                key = tuple(board)
                if key not in seen:
                    seen.add(key)
                    pending.append(candidate)
            else:
                assert candidate.game_over
                assert candidate.current is game.current
                if expected is Result.WON:
                    wins.update((game.current, line) for line in completed)
                    found_ninth_move_win |= candidate.moves_made == 9
                else:
                    found_draw = True
                finished = deepcopy(candidate.__dict__)
                assert candidate.move(0, 0) is Result.REJECTED
                assert candidate.__dict__ == finished

    assert len(seen) == 4520
    assert wins == {
        (player, line) for player in (Player.X, Player.O) for line in WINNING_LINES
    }
    assert found_draw
    assert found_ninth_move_win
