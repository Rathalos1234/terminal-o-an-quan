# O An Quan: a traditional Vietnamese board game for two players.
# Run it with: python3 game.py
#
# The board is a list of 12 numbers. Think of the squares as a loop:
#
#          10   9   8   7   6       <- Player 2's squares
#     11                       5    <- quan squares (one at each end)
#           0   1   2   3   4       <- Player 1's squares
#
# Adding 1 to an index moves to the next square around the loop.
# "% 12" brings us back to square 0 after square 11.

import time

LEFT_QUAN = 11
RIGHT_QUAN = 5
QUAN_SQUARES = [RIGHT_QUAN, LEFT_QUAN]

# Each player's squares, listed from left to right on the screen.
PLAYER_SQUARES = [[0, 1, 2, 3, 4], [10, 9, 8, 7, 6]]

QUAN_POINTS = 10
DAN_PER_SQUARE = 5

# A quan with fewer dan than this in its square is a "quan non" (young quan).
# It can't be captured if the players choose to play with the quan non rule.
QUAN_NON_LIMIT = 5

# How many seconds to wait after each drop, so the moves are easy to follow.
# Make it smaller to speed the game up, or 0 for no waiting.
PAUSE = 0.5

# The title is a list of lines, so it can be shown one line at a time.
TITLE = [
    "+-----------------------------------------------------------+",
    "|                                                           |",
    "|     #       #   #                                         |",
    "|    # #       ###                                          |",
    "|                                                           |",
    "|    ###       ###   #   #      ###   #   #   ###   #   #   |",
    "|   #   #     #   #  ##  #     #   #  #   #  #   #  ##  #   |",
    "|   #   #     #####  # # #     # # #  #   #  #####  # # #   |",
    "|   #   #     #   #  #  ##     #  #   #   #  #   #  #  ##   |",
    "|    ###      #   #  #   #      ## #   ###   #   #  #   #   |",
    "|                                                           |",
    "|             o o o o o   (( QUAN ))   o o o o o            |",
    "|            A traditional Vietnamese board game            |",
    "|                                                           |",
    "+-----------------------------------------------------------+",
]
TITLE_PAUSE = 0.1


# ---------- The rules ----------

def new_board():
    # Every number is worth points: a dan is 1 and a quan is 10.
    dan_squares = [DAN_PER_SQUARE for i in range(5)]
    return dan_squares + [QUAN_POINTS] + dan_squares + [QUAN_POINTS]


def side_is_empty(board, player):
    for square in PLAYER_SQUARES[player]:
        if board[square] > 0:
            return False
    return True


def game_is_over(board):
    return board[LEFT_QUAN] == 0 and board[RIGHT_QUAN] == 0


def is_quan_non(board, quan_left, square):
    # quan_left tells us which quan squares still have their quan. Once the
    # quan is captured, any dan dropped there later can be captured freely.
    if square not in QUAN_SQUARES or not quan_left[square]:
        return False
    dan = board[square] - QUAN_POINTS
    return dan < QUAN_NON_LIMIT


def get_step(player, direction):
    # Player 1's squares count up from left to right (0 to 4), but
    # Player 2's count down (10 to 6). So "right" is +1 for Player 1
    # and -1 for Player 2.
    if player == 0:
        step = 1
    else:
        step = -1

    if direction == "l":
        step = step * -1
    return step


def sow(board, start, step):
    # Pick up a square and drop the pieces one by one. If the square after
    # the last drop has dan in it, pick those up and keep going.
    # The board is shown after every drop.
    # Returns the square where the last piece landed.
    position = start
    keep_sowing = True

    while keep_sowing:
        hand = board[position]
        board[position] = 0
        print("  Picks up {} from {}.".format(hand, square_name(position)))

        while hand > 0:
            position = (position + step) % 12
            board[position] += 1
            hand -= 1
            print("  Drops 1 in {}. {} left in hand.".format(
                square_name(position), hand))
            show_squares(board)
            time.sleep(PAUSE)

        next_square = (position + step) % 12
        if board[next_square] == 0 or next_square in QUAN_SQUARES:
            keep_sowing = False
        else:
            position = next_square

    return position


def capture(board, quan_left, quan_non_on, position, step):
    # An empty square followed by a full one means the full one is captured.
    # This repeats for as long as the empty-then-full pattern continues,
    # but if the quan non rule is on, reaching a quan non ends the turn.
    # Returns the number of points captured.
    captured = 0
    empty_square = (position + step) % 12
    target = (position + 2 * step) % 12

    while board[empty_square] == 0 and board[target] > 0:
        if quan_non_on and is_quan_non(board, quan_left, target):
            print("  Can't capture {}: it is a quan non.".format(square_name(target)))
            break

        print("  Captures {} from {}!".format(board[target], square_name(target)))
        captured += board[target]
        board[target] = 0
        if target in QUAN_SQUARES:
            quan_left[target] = False
        show_squares(board)
        time.sleep(PAUSE)
        empty_square = (target + step) % 12
        target = (target + 2 * step) % 12

    return captured


def refill_side(board, scores, player):
    # A player with an empty side pays 5 points to put 1 dan in each square.
    # A score below 0 means the player has borrowed from the opponent.
    for square in PLAYER_SQUARES[player]:
        board[square] = 1
    scores[player] -= 5


def collect_remaining(board, scores):
    # At the end, each player keeps the dan left on their own side.
    for player in range(2):
        for square in PLAYER_SQUARES[player]:
            scores[player] += board[square]
            board[square] = 0


# ---------- Showing things on the screen ----------

def square_name(square):
    if square == LEFT_QUAN:
        return "the left quan square"
    if square == RIGHT_QUAN:
        return "the right quan square"
    if square < RIGHT_QUAN:
        return "bottom square {}".format(square + 1)
    return "top square {}".format(LEFT_QUAN - square)


def cell(number):
    # Add spaces so that every number takes up the same width.
    text = str(number)
    while len(text) < 3:
        text = " " + text
    return text + " "


def row_text(board, player):
    cells = [cell(board[square]) for square in PLAYER_SQUARES[player]]
    return "|".join(cells)


def show_squares(board):
    # Draws only the squares, without the names and scores.
    border = "+----+----+----+----+----+----+----+"
    print(border)
    print("|    |" + row_text(board, 1) + "|    |")
    print("|" + cell(board[LEFT_QUAN]) + "|----+----+----+----+----|"
          + cell(board[RIGHT_QUAN]) + "|")
    print("|    |" + row_text(board, 0) + "|    |")
    print(border)


def show_board(board, names, scores):
    numbers = "       1    2    3    4    5"
    print()
    print(numbers + "         {} (top): {} points".format(names[1], scores[1]))
    show_squares(board)
    print(numbers + "         {} (bottom): {} points".format(names[0], scores[0]))
    print()


def show_title():
    print()
    for line in TITLE:
        print(line)
        time.sleep(TITLE_PAUSE)
    print()


def show_rules(quan_non_on):
    print("=== HOW TO PLAY ===")
    print()
    print("The big squares at the two ends each hold a quan, worth 10 points.")
    print("The small squares hold dan, worth 1 point each.")
    print()
    print("Agree on who goes first, or play rock paper scissors. That person is")
    print("player 1 and has the bottom row. Player 2 has the top row. Left and")
    print("right are always the way you see them on the screen.")
    print()
    print("On your turn, pick one of your squares and a direction. Its pieces")
    print("are dropped one by one into the next squares. Then look at the")
    print("square after the last drop:")
    print("  - It has dan: pick them up and keep dropping.")
    print("  - It is empty, but the one after it is not: capture that one.")
    print("    You can capture again if the same pattern follows.")
    print("  - Two empty squares, or a quan square with pieces: turn over.")
    print()
    if quan_non_on:
        print("A quan with fewer than {} dan in its square is a \"quan non\" (young".format(
            QUAN_NON_LIMIT))
        print("quan). You can't capture it, and trying to ends your turn.")
    else:
        print("The quan non rule is off, so a quan can be captured at any time.")
    print()
    print("If your side is empty, you pay 5 points to put 1 dan in each square.")
    print("If you can't afford it you borrow from the other player, and your")
    print("score goes below 0 until you pay it back.")
    print("The game ends when both quan squares are empty. You keep the dan")
    print("left on your side, and the most points wins.")
    print()
    print("On your turn, type h to see these rules again, or q to quit.")
    print()


def show_result(names, scores):
    print("Final score: {} {}, {} {}".format(
        names[0], scores[0], names[1], scores[1]))
    if scores[0] > scores[1]:
        print("{} wins!".format(names[0]))
    elif scores[1] > scores[0]:
        print("{} wins!".format(names[1]))
    else:
        print("It's a tie!")


# ---------- Asking the players ----------

def ask_name(number):
    name = input("Name of player {}: ".format(number)).strip()
    if name == "":
        name = "Player {}".format(number)
    return name


def ask_quan_non():
    # Returns True to play with the quan non rule, or False to play without it.
    print("A \"quan non\" is a quan with fewer than {} dan in its square.".format(
        QUAN_NON_LIMIT))
    print("With the quan non rule, it can't be captured.")
    while True:
        answer = input("Play with the quan non rule? (y/n): ").strip().lower()
        if answer in ["y", "yes"]:
            return True
        if answer in ["n", "no"]:
            return False
        print("Please type y or n.")


def ask_square(board, names, scores, player, quan_non_on):
    # Keeps asking until the answer is allowed.
    # Returns an index on the board, or None if the player wants to quit.
    while True:
        answer = input("Pick a square (1-5, or h for the rules): ").strip().lower()
        if answer == "q":
            return None
        if answer == "h":
            # Show the board again too, because the rules push it off screen.
            show_rules(quan_non_on)
            show_board(board, names, scores)
            continue
        if answer not in ["1", "2", "3", "4", "5"]:
            print("Please type a number from 1 to 5, h for the rules, or q to quit.")
            continue

        square = PLAYER_SQUARES[player][int(answer) - 1]
        if board[square] == 0:
            print("That square is empty. Pick another one.")
            continue
        return square


def ask_direction():
    # Returns "l" or "r", or None if the player wants to quit.
    while True:
        answer = input("Direction, left or right (l/r): ").strip().lower()
        if answer == "q":
            return None
        if answer in ["l", "left"]:
            return "l"
        if answer in ["r", "right"]:
            return "r"
        print("Please type l or r, or q to quit.")


# ---------- Playing the game ----------

def play():
    show_title()
    quan_non_on = ask_quan_non()
    print()
    show_rules(quan_non_on)
    names = [ask_name(1), ask_name(2)]
    board = new_board()
    quan_left = {LEFT_QUAN: True, RIGHT_QUAN: True}
    scores = [0, 0]
    player = 0

    while not game_is_over(board):
        if side_is_empty(board, player):
            print("{}'s side is empty, so they pay 5 points to refill it.".format(
                names[player]))
            refill_side(board, scores, player)

        show_board(board, names, scores)
        print("{}'s turn".format(names[player]))

        square = ask_square(board, names, scores, player, quan_non_on)
        if square == None:
            print("Thanks for playing!")
            return
        direction = ask_direction()
        if direction == None:
            print("Thanks for playing!")
            return

        print()
        step = get_step(player, direction)
        last_square = sow(board, square, step)
        captured = capture(board, quan_left, quan_non_on, last_square, step)
        scores[player] += captured
        print("{} captured {} points this turn.".format(names[player], captured))

        # Switch players: 0 becomes 1, and 1 becomes 0.
        player = 1 - player

    print()
    print("Both quan squares are empty, so the game is over!")
    collect_remaining(board, scores)
    show_board(board, names, scores)
    show_result(names, scores)


# Only start the game when this file is run, not when it is imported.
if __name__ == "__main__":
    play()
