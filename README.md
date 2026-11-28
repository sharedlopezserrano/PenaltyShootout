# Overview

As a software engineer, I want to understand how real programs are built, and games are a great way to practice because they combine many ideas in one project: graphics, user input, moving objects, game logic, sound and saving data. With this project I wanted to learn how a Python game framework works and how to organize a bigger program into several files and classes.

**Penalty Shootout** is a 2D football game made with Python and the Pygame library. You are the kicker and the computer is the goalkeeper. You have to score goals to pass 5 levels, and the goalkeeper gets faster in every level. The game saves the best times in a local leaderboard.

**How to play:**

1. When the game opens, type your name and press **OK** (or Enter).
2. Press **START** (or Enter) in the main menu. A whistle sounds and the first level begins.
3. **Click with the mouse** inside the goal to shoot the ball to that place. The ball only moves if you click above the penalty area.
4. Each level gives you **5 shots**. You must score a number of goals to pass the level: 2 goals in level 1, 3 in level 2, 4 in level 3, and 5 in levels 4 and 5.
5. The goalkeeper is faster in every level. If he catches the ball, you see **SAVED!**. If the ball goes outside the goal, you see **MISS!**.
6. If you fail a level, press **TRY AGAIN** to play the same level again. If you pass it, press **NEXT LEVEL**.
7. If you pass all 5 levels, you win. The game shows your total time and the **top 5 leaderboard** with names. You can press **PLAY AGAIN** or go back to the **MAIN MENU**.

Other keys: **Enter** or **Space** confirm the buttons, and **Esc** closes the game.

The purpose of this software is to practice the Python language and a game framework in a real project. I practiced classes and objects (sprites), the game loop, event handling with keyboard and mouse, game states (menu, playing, level complete, game over, victory), collision detection with image masks, sound effects, and reading and writing files for the leaderboard.

[Software Demo Video](http://youtube.link.goes.here)

# Development Environment

- Python 3 and the terminal to run the game (`py main.py`)
- A code editor of my choice (write here the one you used, for example VS Code or PyCharm)
- Git and GitHub for version control

The game is written in **Python** and uses one external library:

- **Pygame**: graphics, mouse and keyboard events, sprites, collisions, sound and the game loop

It also uses the Python standard library: `os` (file paths), `random` (goalkeeper movement), and file reading and writing for `leaderboard.txt`.

To install and run:

```
py -m pip install pygame
py main.py
```

Project files:

```
penalty_shootout/
├── main.py            # Game class: game loop, states, levels, drawing
├── objects.py         # Ball, Goalkeeper, Sounds and Leaderboard classes
├── ui.py              # Button class and text helpers
├── goalkeeper.png     # Goalkeeper image
├── ball.png           # Ball image (optional)
├── goalsound.mp3      # Sounds: goal, whistle (wistle.mp3), catch,
├── wistle.mp3         #         lose, win and victory
├── catch.mp3
├── lose.mp3
├── win.mp3
├── victory.mp3
└── leaderboard.txt    # Created automatically after the first win
```

# Useful Websites

* [Pygame Documentation](https://www.pygame.org/docs/)
* [Pygame Official Website](https://www.pygame.org/)
* [Python Documentation](https://docs.python.org/3/)
* [Real Python: PyGame, a Primer on Game Programming](https://realpython.com/pygame-a-primer/)
* [Markdown Cheat Sheet](https://www.markdownguide.org/cheat-sheet/)

# Future Work

* Add a new sub-game where the user is the goalkeeper and the computer shoots the penalty
* Change the goalkeeper with different skins
* Improve the sound when the ball goes outside the net (a better "miss" sound)