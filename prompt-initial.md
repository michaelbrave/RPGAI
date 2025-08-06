# Claude Code Prompt: D&D Dungeon Master Assistant - Foundation Phase

## Project Overview
Create a command-line D&D Dungeon Master assistant using Python that combines logic programming (pyDatalog) with procedural generation. This will be a text-based adventure system initially, with plans for future GUI and LLM integration.

## Architecture Requirements

### Core System Design
- **Modular plugin architecture** for easy extension
- **JSON-based rule system** for easy editing of game logic
- **Procedural generation** using chained JSON templates
- **Logic engine** using pyDatalog (with architecture to swap engines later)
- **Command-line interface** for interaction

### Project Structure
```
dm_assistant/
├── core/
│   ├── __init__.py
│   ├── logic_engine.py      # pyDatalog wrapper with JSON rule loading
│   ├── world_forge.py       # Procedural generation system
│   ├── game_state.py        # Session state management
│   └── cli_interface.py     # Command-line interface
├── tools/
│   ├── __init__.py
│   ├── tool_manager.py      # Plugin system manager
│   ├── dice_roller/
│   │   ├── __init__.py
│   │   ├── plugin.py        # Dice rolling tool
│   │   └── data.json        # Dice configurations
│   └── room_generator/
│       ├── __init__.py
│       ├── plugin.py        # Room generation tool
│       └── templates/       # Room templates
├── content/
│   ├── rules/
│   │   ├── core_rules.json  # Basic OSR-style rules
│   │   └── schemas.json     # Rule validation schemas
│   ├── templates/
│   │   ├── rooms.json       # Room generation templates
│   │   ├── monsters.json    # Monster templates
│   │   └── items.json       # Item templates
│   └── schemas/
│       └── validation.json  # JSON schema definitions
├── tests/
│   ├── __init__.py
│   ├── test_logic_engine.py
│   ├── test_world_forge.py
│   └── test_tools.py
├── requirements.txt
├── main.py                  # Entry point
└── README.md
```

## Implementation Requirements

### Phase 1: Core Foundation

#### 1. Dependencies and Setup
- Create requirements.txt with: `pyDatalog`, `jsonschema`, `click` (for CLI), `pytest` (for testing)
- Set up proper Python package structure with __init__.py files
- Create a main.py entry point

#### 2. Logic Engine (core/logic_engine.py)
```python
class LogicEngine:
    """Wrapper for pyDatalog with JSON rule loading capability"""
    
    def __init__(self):
        # Initialize pyDatalog
        # Set up fact and rule storage
        
    def load_rules_from_json(self, json_file_path: str):
        """Load rules from JSON format into pyDatalog"""
        # Parse JSON rules and convert to pyDatalog syntax
        
    def add_fact(self, predicate: str, *args):
        """Add a fact to the knowledge base"""
        
    def query(self, query_string: str):
        """Execute a query and return results"""
        
    def get_all_facts(self, predicate: str = None):
        """Retrieve facts, optionally filtered by predicate"""
```

#### 3. Game State Manager (core/game_state.py)
```python
class GameState:
    """Manages current game session state"""
    
    def __init__(self):
        # Current player state, location, inventory, etc.
        # Integration with logic engine for state queries
        
    def update_state(self, updates: dict):
        """Update game state and sync with logic engine"""
        
    def save_state(self, filename: str):
        """Save current state to file"""
        
    def load_state(self, filename: str):
        """Load state from file"""
```

#### 4. World Forge (core/world_forge.py)
```python
class WorldForge:
    """Procedural generation system using JSON templates"""
    
    def __init__(self, templates_path: str):
        # Load all JSON templates
        # Set up template chaining system
        
    def generate_content(self, template_id: str, **constraints):
        """Generate content from template with optional constraints"""
        # Weighted random selection
        # Recursive template chaining
        # Return structured dictionary
        
    def validate_generation(self, generated_content: dict, logic_engine):
        """Validate generated content against logic rules"""
```

#### 5. Tool System Foundation

##### Tool Manager (tools/tool_manager.py)
```python
class DMTool:
    """Base class for all DM tools"""
    
    def __init__(self):
        self.name = ""
        self.description = ""
        self.capabilities = []
    
    def execute(self, command: str, **kwargs):
        raise NotImplementedError
    
    def get_help(self):
        """Return help text for this tool"""

class ToolManager:
    """Manages and coordinates all DM tools"""
    
    def __init__(self):
        self.tools = {}
        self.load_plugins()
    
    def register_tool(self, tool: DMTool):
        """Register a new tool"""
        
    def execute_tool(self, tool_name: str, command: str, **kwargs):
        """Execute a tool command"""
        
    def list_tools(self):
        """List all available tools and their capabilities"""
```

##### Dice Roller Tool (tools/dice_roller/plugin.py)
```python
class DiceRoller(DMTool):
    """Dice rolling tool with various dice types and modifiers"""
    
    def __init__(self):
        super().__init__()
        self.name = "dice_roller"
        self.capabilities = ["roll", "advantage", "disadvantage", "custom"]
    
    def execute(self, command: str, **kwargs):
        """
        Handle commands like:
        - roll 1d20
        - roll 3d6
        - roll 1d20+5
        - advantage 1d20
        """
        
    def parse_dice_notation(self, dice_string: str):
        """Parse dice notation like '3d6+2' into components"""
        
    def roll_dice(self, num_dice: int, die_type: int, modifier: int = 0):
        """Perform the actual dice rolling"""
```

##### Room Generator Tool (tools/room_generator/plugin.py)
```python
class RoomGenerator(DMTool):
    """Generate dungeon rooms using templates"""
    
    def __init__(self):
        super().__init__()
        self.name = "room_generator"
        self.capabilities = ["generate_room", "generate_encounter", "list_templates"]
    
    def execute(self, command: str, **kwargs):
        """Generate rooms, encounters, etc."""
```

#### 6. CLI Interface (core/cli_interface.py)
```python
class CLIInterface:
    """Command-line interface for the DM assistant"""
    
    def __init__(self):
        # Initialize all core systems
        # Set up command parsing
        
    def start_session(self):
        """Start interactive CLI session"""
        
    def process_command(self, user_input: str):
        """Parse and execute user commands"""
        
    def display_help(self):
        """Show available commands"""
```

### Initial Content Files

#### Core Rules (content/rules/core_rules.json)
Basic OSR-style rules focusing on:
- Ability score modifiers
- Saving throw mechanics  
- Basic combat resolution
- Movement and exploration

#### Room Templates (content/templates/rooms.json)
Simple room generation templates with:
- Basic room types (corridor, chamber, entrance, etc.)
- Size variations
- Feature options
- Connection possibilities

#### Dice Configurations (tools/dice_roller/data.json)
Standard dice types and common rolling scenarios

### Testing Requirements
- Write pytest tests for each core component
- Test JSON loading and validation
- Test tool plugin system
- Test basic game state management
- Include example data for testing

### Initial Commands to Implement
- `help` - Show available commands
- `roll <dice>` - Roll dice (e.g., "roll 3d6", "roll 1d20+5")
- `generate room` - Generate a random room
- `state` - Show current game state
- `query <logic_query>` - Query the logic engine
- `quit` - Exit the program

## Success Criteria
After this implementation phase, the system should:
1. Successfully load and execute JSON-based logic rules
2. Generate random rooms using template chaining
3. Roll dice with various notations
4. Maintain game state between commands
5. Support easy addition of new tools via plugin system
6. Pass all tests
7. Provide a working CLI interface for basic DM tasks

## Development Notes
- Use type hints throughout
- Include comprehensive docstrings
- Design interfaces to be swappable (especially logic engine)
- Make JSON schemas strict but extensible
- Focus on clean separation between components
- Prioritize testability and modularity

Start with the project structure and core classes, then implement the dice roller as the first working tool to validate the plugin system.