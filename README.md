# MindMatrix - AI Enhanced Memory Game

MindMatrix is a high-stakes, AI-powered sequence memory game built with Python and Pygame. It challenges users' working memory and reaction times while an underlying Artificial Intelligence dynamically adjusts the game's difficulty based on real-time performance metrics.

## Features

- **Dynamic Difficulty Adjustment**: The AI monitors your reaction time and accuracy, dynamically adjusting the speed and sequence complexity (spatial difficulty).
- **Procedural Sequence Generation**: Sequences aren't just random; they simulate intelligent paths, switching between neighbor-aware routing and distant jumps depending on the AI's internal state.
- **Predictive Cognitive Fatigue Modeling**: Uses linear regression over your recent reaction times to forecast cognitive fatigue and provide feedback such as "Flow state" or "Critical fatigue slope".
- **Survival Module**: A high-stakes race against the clock! 
  - Start with 30 seconds.
  - Earn **+5 seconds** for correct sequences.
  - Suffer an **-8 second penalty** for mistakes.
- **Persistent Highscores**: Saves your highest level reached across sessions.
- **Performance Data Visualization**: Generates an interactive graph displaying your session accuracy history.
- **Native Resolution Scaling**: Scalable virtual vector resolution engine that looks crisp on any full-screen display.

## Installation

1. Ensure you have Python 3.x installed.
2. Install the required dependency (`pygame`):
   ```bash
   pip install pygame
   ```

## How to Play

1. Run the `main.py` file to start the game:
   ```bash
   python main.py
   ```
2. Select your preferred **Matrix Density** (3x3, 5x5, or 7x7) and **AI Clock Speed** (SLW, MED, FST).
3. Click **Start Survival Module**.
4. The AI will show you a sequence of highlighted tiles.
5. Repeat the sequence by clicking the tiles in the correct order.
6. Try to survive as long as possible before the timer runs out!

## Project Structure

- `main.py` - Entry point to launch the game.
- `game.py` - Main game engine containing UI handling, events, AI core, and drawing logic.
- `settings.py` - Global configuration definitions (grid sizes and speed delays).
- `highscore.json` - Automatically generated runtime persistence file. 

## Technologies Used

- **Python 3**
- **Pygame**
