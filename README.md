# Terminal Ô Ăn Quan

Ô Ăn Quan is a traditional Vietnamese board game for two players. This version
runs in the terminal and is written in Python.

```
       1    2    3    4    5         Lan (top): 0 points
+----+----+----+----+----+----+----+
|    |  5 |  5 |  5 |  5 |  5 |    |
| 10 |----+----+----+----+----| 10 |
|    |  5 |  5 |  5 |  5 |  5 |    |
+----+----+----+----+----+----+----+
       1    2    3    4    5         Khoa (bottom): 0 points
```

## Features

- Two players take turns on the same computer.
- The board is shown after every piece is dropped, so you can follow each move.
- You choose whether to play with the "quan non" rule.
- The rules are built in. Type `h` on your turn to see them.

## How to run it

You need Python 3. There is nothing else to install.

```
git clone https://github.com/Rathalos1234/terminal-o-an-quan.git
cd terminal-o-an-quan
python3 game.py
```

On Windows, you may need to type `python game.py` instead.

## Controls

| When the game asks for | Type |
|---|---|
| The quan non rule | `y` or `n` |
| A square | `1` to `5`, counted from left to right |
| A direction | `l` for left or `r` for right, as you see it on the screen |

When picking a square, you can also type `h` to see the rules. When picking a
square or a direction, type `q` to quit.

## Rules

**The board.** Each player has five small squares. Every small square starts
with 5 *dân* (peasants), worth 1 point each. The big square at each end starts
with a *quan* (mandarin), worth 10 points. The number in a square is how many
points are in it.

**Your turn.** Pick one of your squares that has pieces in it, and a direction.
All of its pieces are dropped one by one into the next squares, including the
quan squares. Then look at the square after the last drop:

- **It is a small square with dân:** pick them up and keep dropping.
- **It is empty, and the one after it has pieces:** capture all of those
  pieces. If the same pattern follows, capture again.
- **It is empty, and so is the one after it:** your turn ends.
- **It is a quan square with pieces:** your turn ends.

**Quan non (optional).** A quan with fewer than 5 dân in its square is a
"quan non", or young quan. If you play with this rule, it can't be captured.

**Empty side.** If your five squares are empty at the start of your turn, you
pay 5 points to put 1 dân in each of them. If you don't have enough points, you
borrow from the other player and your score goes below 0.

**The end.** The game ends when both quan squares are empty. Each player keeps
the dân left on their own side, and the player with the most points wins.

### Example move

The bottom player starts the game with square 3, going right:

1. They pick up 5 dân and drop them in bottom squares 4 and 5, the right quan
   square, and top squares 5 and 4.
2. The next square, top square 3, has 5 dân. They pick those up and drop them in
   top squares 2 and 1, the left quan square, and bottom squares 1 and 2.
3. The next square, bottom square 3, is now empty, and bottom square 4 has 6
   dân. They capture those 6 points.

```
+----+----+----+----+----+----+----+
|    |  6 |  6 |  0 |  6 |  6 |    |
| 11 |----+----+----+----+----| 11 |
|    |  6 |  6 |  0 |  0 |  6 |    |
+----+----+----+----+----+----+----+
```

### Where the rules come from

Ô Ăn Quan is played differently from place to place. This game follows the rules
on [boardgameviet.vn](https://boardgameviet.vn/blogs/cach-choi-luat-choi/1000040066-o-an-quan-boardgame-dan-gian-cua-tre-em-viet-nam).
That page says a quan can be worth 10 or 5 points, and this game uses 10.

## How the code works

Everything is in `game.py`. The board is a list of 12 numbers, treated as a loop:

```
     10  9  8  7  6
 11                  5
      0  1  2  3  4
```

Moving to the next square means adding or subtracting 1, and `% 12` wraps
around at the ends. These two functions do most of the work:

- `sow()` drops the pieces and keeps going until the move has to stop.
- `capture()` takes pieces for as long as the empty-then-full pattern continues.

To speed the game up or slow it down, change `PAUSE` near the top of `game.py`.
