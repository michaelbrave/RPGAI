# D&D Dungeon Master Assistant

A command-line D&D Dungeon Master assistant that combines logic programming with procedural generation. This tool helps DMs manage game sessions, generate content, and make rule-based decisions using a modular, extensible architecture.

## Features

- **Logic Programming**: Uses pyDatalog for rule-based game logic and queries
- **Procedural Generation**: Generate rooms, encounters, and dungeons using JSON templates
- **Modular Plugin System**: Easy-to-extend tool architecture
- **Game State Management**: Track players, inventory, time, and world state
- **Dice Rolling**: Comprehensive dice rolling with advantage/disadvantage support
- **CLI Interface**: Interactive command-line interface for all features

## Quick Start

### Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

   for venv:
   source .venv/bin/activate
   deactivate to leave

3. Run the assistant:
   ```bash
   python main.py
   ```

### Basic Usage

```
DM> help                    # Show available commands
DM> roll 1d20+5            # Roll dice with modifier
DM> roll advantage 1d20    # Roll with advantage
DM> generate room          # Generate a random room
DM> generate encounter     # Generate a random encounter
DM> new                    # Start a new game session
DM> state                  # Show current game state
DM> quit                   # Exit the program
```

## Project Structure

```
dm_assistant/
├── core/                   # Core system modules
│   ├── logic_engine.py     # pyDatalog wrapper with JSON rule loading
│   ├── world_forge.py      # Procedural generation system
│   ├── game_state.py       # Session state management
│   └── cli_interface.py    # Command-line interface
├── tools/                  # Plugin system
│   ├── tool_manager.py     # Plugin system manager
│   ├── dice_roller/        # Dice rolling tool
│   └── room_generator/     # Room generation tool
├── content/                # Game content and rules
│   ├── rules/              # Logic rules in JSON format
│   ├── templates/          # Generation templates
│   └── schemas/            # JSON schema definitions
└── tests/                  # Test suite
```

## Architecture

### Core Components

- **LogicEngine**: Wraps pyDatalog for rule-based logic with JSON rule loading
- **GameState**: Manages session state and integrates with the logic engine
- **WorldForge**: Handles procedural content generation from JSON templates
- **ToolManager**: Plugin system for extending functionality

### Plugin System

Tools are plugins that extend the `DMTool` base class:

```python
class MyTool(DMTool):
    def __init__(self):
        super().__init__()
        self.name = "my_tool"
        self.capabilities = ["my_command"]
    
    def execute(self, command, **kwargs):
        if command == "my_command":
            return {"result": "success"}
```

### JSON-Based Configuration

Rules, templates, and content are defined in JSON files for easy editing:

**Rules** (`content/rules/core_rules.json`):
```json
{
  "predicates": ["ability_modifier", "player_stat"],
  "facts": [
    {"predicate": "ability_modifier", "args": [15, 2]}
  ],
  "rules": [
    {"rule": "strong_character(Player) <= player_stat(Player, 'strength', Str) & (Str >= 15)"}
  ]
}
```

**Templates** (`content/templates/rooms.json`):
```json
{
  "chamber": {
    "size": {
      "type": "random_choice",
      "options": ["small", "medium", "large"],
      "weights": [0.3, 0.5, 0.2]
    },
    "features": {
      "type": "list_of",
      "count": [1, 3],
      "item": {
        "type": "random_choice",
        "options": ["altar", "statue", "pool"]
      }
    }
  }
}
```

## Available Commands

### Session Management
- `new` - Start a new game session
- `save [filename]` - Save current session
- `load [filename]` - Load a saved session
- `state` - Show current game state

### Dice Rolling
- `roll <dice>` - Roll dice (e.g., "1d20+5", "3d6")
- `roll advantage <dice>` - Roll with advantage
- `roll disadvantage <dice>` - Roll with disadvantage

### Content Generation  
- `generate room [type=chamber] [size=large]` - Generate a room
- `generate encounter [difficulty=medium] [party_level=3]` - Generate an encounter
- `generate dungeon [rooms=5] [theme=crypt]` - Generate a small dungeon

### Logic Queries
- `query <logic_query>` - Query the logic engine (e.g., "player(X)")

### Tool Management
- `tools` - List available tools and capabilities

## Examples

### Generate a Large Chamber
```
DM> generate room type=chamber size=large
🏰 Generated Room (chamber)
========================================
Size: large
Shape: rectangular
Dimensions: 45 x 52 ft
Ceiling: high (15-20 ft)
Exits: 3
Lighting: pitch black
Condition: weathered

Features:
  • Ancient altar with dark stains
  • Crumbling stone columns
  • Strange symbols on the walls

Treasure: hidden
```

### Roll Dice with Advantage
```
DM> roll advantage 1d20+8
🎲 Advantage: [15, 23] -> 23
```

### Query Game Logic
```
DM> query ability_modifier(15, X)
Query results (1 found):
  1: (2,)
```

## Testing

Run the test suite:
```bash
pytest dm_assistant/tests/
```

## Extending the System

### Adding New Tools

1. Create a new directory in `tools/`
2. Implement a plugin class extending `DMTool`
3. The tool manager will automatically discover and load it

### Adding New Rules

Edit or create JSON files in `content/rules/` following the schema:
- `predicates`: List of predicate names
- `facts`: Static facts to load
- `rules`: Logic programming rules in pyDatalog syntax

### Adding New Templates

Create JSON templates in `content/templates/` with generation specifications:
- `random_choice`: Choose from options with optional weights
- `random_int`: Generate random integers in a range
- `dice_roll`: Roll dice for values
- `list_of`: Generate lists of items
- `conditional`: Conditional generation based on constraints

## Requirements

- Python 3.7+
- pyDatalog
- jsonschema  
- click
- pytest (for testing)

## License

This project is provided as-is for educational and personal use.