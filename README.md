# AI Dungeon Master - Interactive RPG Game

An AI-powered text-based RPG with a beautiful GUI, real dice mechanics, and infinite replayability. Every adventure is unique, powered by Google's Gemini AI!

## Features

### Real Dice Mechanics

- **d20 Skill Check System**: Roll dice to determine action success
- **Critical Hits & Failures**: Natural 20s and 1s for dramatic moments
- **Difficulty Levels**: From Very Easy (DC 5) to Very Hard (DC 30)
- The AI respects dice results - no cheating!

### Save & Load System

- **Auto-save** after every turn
- **Multiple save slots** with timestamps
- **Save metadata** shows level, location, and health
- Built with Python's pickle for reliable persistence

### Visual Status Tracking

- **Health Bar**: Color-coded (green → orange → red)
- **Experience Bar**: Track progress to next level
- **Real-time Stats**: Level, gold, and location display
- **Inventory System**: Visual list of all items

### Infinite Replayability

- Every game is completely unique
- AI generates dynamic stories based on your choices
- Thousands of possible scenarios
- No two adventures are the same!

## Quick Start

### 1. Installation

```bash
# Clone or download this repository
cd "RPG game"

# Install dependencies
pip install -r requirements.txt
```

### 2. Get a FREE Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your key (it's completely free!)

### 3. Run the Game

```bash
python main.py
```

### 4. Configure & Play

1. In the game, go to **Game → Configure API Key**
2. Paste your Gemini API key
3. Go to **Game → New Game**
4. Start your adventure!

## 🎮 How to Play

### Basic Actions

1. Type what you want to do in the action box
2. Press **Enter** or click **Submit**
3. The AI generates the story outcome

**Example:**

```
You: I examine the old chest in the corner
AI: The chest is locked with an ancient mechanism...
```

### Skill Checks (Dice Rolls)

1. Type your action
2. Click ** Skill Check**
3. Choose difficulty:
   - **5** - Very Easy (nearly automatic)
   - **10** - Easy (likely to succeed)
   - **15** - Medium (50/50 chance)
   - **20** - Hard (challenging)
   - **25+** - Very Hard (requires luck)
4. The game rolls a d20 and applies the result

**Example:**

```
You: I try to pick the lock
 Rolled 18 vs DC 15 - SUCCESS!
AI: Your nimble fingers work the lock mechanism...
```

### Game Mechanics

#### Health System

- Starts at **100 HP**
- Increases when you level up (+10 per level)
- Drops to 0 = Game Over
- Restored by healing items, rest, or magic

#### Experience & Leveling

- Gain XP from completing challenges
- **100 XP** = 1 level up
- Leveling up restores full health
- Higher levels = more max health

#### Inventory

- Collect items during your adventure
- Items appear in the right panel
- Some items grant special abilities
- The AI tracks what you have

#### Gold

- Earn gold from treasure and quests
- Use it to buy items (if you find a merchant!)
- Track your wealth in real-time

### Saving Your Game

**Auto-save**: Automatically saves after each action to "autosave"

**Manual Save**:

1. Go to **Game → Save Game**
2. Enter a name (e.g., "before_dragon_fight")
3. Your progress is saved!

**Loading**:

1. Go to **Game → Load Game**
2. Select a save from the list
3. Continue your adventure!

## Tips for Better Adventures

1. **Be Specific**: "I attack with my sword" → "I swing my rusty sword at the goblin's legs"

2. **Use Skill Checks Wisely**: Save them for important actions like:

   - Combat attacks
   - Lock picking
   - Persuasion attempts
   - Climbing/jumping dangerous obstacles

3. **Check Your Inventory**: The AI gives you items - use them!

4. **Save Often**: Before making risky decisions, save your game

5. **Roleplay**: The AI responds to personality! Be brave, sneaky, diplomatic, or chaotic

6. **Experiment**: Try unconventional solutions - the AI adapts!

## Project Structure

```
RPG game/
├── main.py              # GUI application
├── game_engine.py       # AI logic, dice roller, game state
├── save_manager.py      # Save/load system
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── saves/              # Your saved games (auto-created)
```

## Technical Details

### Tech Stack

- **Python 3.8+**: Core language
- **tkinter**: GUI framework (included with Python)
- **google-generativeai**: Gemini API client
- **pickle**: Save/load serialization
- **threading**: Async AI responses

### AI Integration

- Uses **Gemini 1.5 Flash** (free tier)
- Structured prompts ensure consistent game data
- Parses AI responses for health, gold, XP, and items
- Enforces dice roll outcomes on AI narration

### Dice System

- Standard d20 mechanics (like D&D)
- Supports any dice notation: `1d20`, `2d6+3`, etc.
- Critical hits (natural 20) always succeed
- Critical failures (natural 1) always fail

### Save System

- Binary saves with pickle (small file size)
- JSON exports for debugging
- Stores complete game state including:
  - Stats (health, gold, XP, level)
  - Inventory
  - Chat history
  - Location
  - Timestamps

## Troubleshooting

### "API key not configured"

- Make sure you entered your Gemini API key
- Check it doesn't have extra spaces
- Get a new key at [Google AI Studio](https://makersuite.google.com/app/apikey)

### "AI Error" or timeouts

- Check your internet connection
- Gemini API might be rate-limited (free tier limits)
- Wait a moment and try again

### Game runs slowly

- First response is always slower (AI "warms up")
- Use shorter, clearer actions
- Restart the game if it persists

### Can't load saved game

- Make sure the `saves/` folder exists
- Check file permissions
- Try creating a new save first

## Customization Ideas

Want to modify the game? Here are some ideas:

1. **Change AI Model**: Edit `game_engine.py`, line 158

   ```python
   self.model = genai.GenerativeModel('gemini-1.5-pro')  # More creative!
   ```

2. **Adjust Starting Stats**: Edit `game_engine.py`, `GameState.__init__()`

3. **Change Theme**: Modify colors in `main.py` (search for hex colors like `#2b2b2b`)

4. **Add More Stats**: Extend `GameState` with new attributes (mana, stamina, etc.)

5. **Custom Dice**: Create new methods in `DiceRoller` class
