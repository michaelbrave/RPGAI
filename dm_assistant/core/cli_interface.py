"""Command-line interface for the DM Assistant."""

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .logic_engine import LogicEngine
from .game_state import GameState
from .world_forge import WorldForge
from ..tools.tool_manager import ToolManager


class CLIInterface:
    """Command-line interface for the DM assistant."""

    def __init__(self):
        """Initialize the CLI interface."""
        # Initialize core systems
        self.logic_engine = LogicEngine()
        self.game_state = GameState(self.logic_engine)
        self.world_forge = WorldForge(self._get_templates_path())
        self.tool_manager = ToolManager(self._get_tools_path())
        
        # Load default rules if available
        self._load_default_rules()
        
        # CLI state
        self.running = True
        self.session_active = False
        
    def _get_templates_path(self) -> str:
        """Get the path to templates directory."""
        base_path = Path(__file__).parent.parent
        return str(base_path / 'content' / 'templates')
        
    def _get_tools_path(self) -> str:
        """Get the path to tools directory."""
        base_path = Path(__file__).parent.parent
        return str(base_path / 'tools')
        
    def _load_default_rules(self) -> None:
        """Load default rules if available."""
        try:
            rules_path = Path(__file__).parent.parent / 'content' / 'rules' / 'core_rules.json'
            if rules_path.exists():
                self.logic_engine.load_rules_from_json(str(rules_path))
        except Exception as e:
            print(f"Warning: Could not load default rules: {e}")
            
    def start_session(self) -> None:
        """Start interactive CLI session."""
        print("=== D&D Dungeon Master Assistant ===")
        print("Type 'help' for available commands or 'quit' to exit.")
        print()
        
        while self.running:
            try:
                user_input = input("DM> ").strip()
                if user_input:
                    self.process_command(user_input)
            except (KeyboardInterrupt, EOFError):
                print("\nGoodbye!")
                break
                
    def process_command(self, user_input: str) -> None:
        """Parse and execute user commands.
        
        Args:
            user_input: Raw user input string
        """
        try:
            # Parse command and arguments
            parts = user_input.split()
            if not parts:
                return
                
            command = parts[0].lower()
            args = parts[1:] if len(parts) > 1 else []
            
            # Handle built-in commands
            if command == "help":
                self.display_help()
            elif command == "quit" or command == "exit":
                self.running = False
                print("Goodbye!")
            elif command == "state":
                self.show_game_state()
            elif command == "query":
                if args:
                    query = " ".join(args)
                    self.execute_query(query)
                else:
                    print("Usage: query <logic_query>")
            elif command == "new":
                self.new_session()
            elif command == "save":
                filename = args[0] if args else "savegame.json"
                self.save_session(filename)
            elif command == "load":
                filename = args[0] if args else "savegame.json"
                self.load_session(filename)
            elif command == "tools":
                self.list_tools()
            elif command == "roll":
                self.handle_dice_roll(args)
            elif command == "generate":
                self.handle_generation(args)
            elif command == "character":
                self.handle_character_command(args)
            elif command == "dungeon":
                self.handle_dungeon_command(args)
            else:
                # Try to execute as tool command
                self.execute_tool_command(command, args)
                
        except Exception as e:
            print(f"Error: {e}")
            
    def display_help(self) -> None:
        """Show available commands."""
        help_text = """
Available Commands:
  help                    - Show this help message
  quit, exit             - Exit the program
  
Session Management:
  new                    - Start a new game session
  save [filename]        - Save current session (default: savegame.json)
  load [filename]        - Load a saved session (default: savegame.json)
  state                  - Show current game state
  
Logic Engine:
  query <query>          - Query the logic engine
  
Tools:
  tools                  - List available tools
  roll <dice>            - Roll dice (e.g., "roll 1d20+5", "roll 3d6")
  generate room          - Generate a random room
  generate encounter     - Generate a random encounter
  character create       - Generate a character
  character npc          - Generate an NPC
  dungeon create         - Generate a dungeon
  
Examples:
  roll 1d20+5           - Roll d20 with +5 modifier
  roll advantage 1d20   - Roll with advantage
  generate room type=chamber size=large
  character create level=3 race=elf class=wizard
  dungeon create theme=crypt rooms=8 party_level=3
  query player(X)       - Find all players
  state                 - Show current game state
"""
        print(help_text)
        
    def show_game_state(self) -> None:
        """Display current game state."""
        state = self.game_state.get_state()
        
        print("\n=== Current Game State ===")
        print(f"Session ID: {state.get('session_id', 'None')}")
        print(f"Current Location: {state.get('current_location', 'None')}")
        
        # Show time
        time_state = state.get('time', {})
        print(f"Game Time: Day {time_state.get('day', 1)}, {time_state.get('hour', 8):02d}:{time_state.get('minute', 0):02d}")
        
        # Show players
        players = state.get('players', {})
        if players:
            print(f"Players ({len(players)}):")
            for player_id, player_data in players.items():
                print(f"  {player_id}: {player_data}")
        else:
            print("Players: None")
            
        # Show inventory
        inventory = state.get('inventory', {})
        if inventory:
            print("Inventory:")
            for item, quantity in inventory.items():
                print(f"  {item}: {quantity}")
        else:
            print("Inventory: Empty")
            
        print()
        
    def execute_query(self, query: str) -> None:
        """Execute a logic engine query.
        
        Args:
            query: Query string to execute
        """
        try:
            results = self.logic_engine.query(query)
            if results:
                print(f"Query results ({len(results)} found):")
                for i, result in enumerate(results, 1):
                    print(f"  {i}: {result}")
            else:
                print("No results found.")
        except Exception as e:
            print(f"Query error: {e}")
            
    def new_session(self) -> None:
        """Start a new game session."""
        import uuid
        session_id = str(uuid.uuid4())[:8]
        
        self.game_state.update_state({
            'session_id': session_id,
            'current_location': 'starting_area',
            'time': {'day': 1, 'hour': 8, 'minute': 0}
        })
        
        print(f"New session started: {session_id}")
        self.session_active = True
        
    def save_session(self, filename: str) -> None:
        """Save current session.
        
        Args:
            filename: File to save to
        """
        try:
            self.game_state.save_state(filename)
            print(f"Session saved to {filename}")
        except Exception as e:
            print(f"Error saving session: {e}")
            
    def load_session(self, filename: str) -> None:
        """Load a saved session.
        
        Args:
            filename: File to load from
        """
        try:
            self.game_state.load_state(filename)
            print(f"Session loaded from {filename}")
            self.session_active = True
        except Exception as e:
            print(f"Error loading session: {e}")
            
    def list_tools(self) -> None:
        """List all available tools."""
        tools_info = self.tool_manager.list_tools()
        
        if not tools_info:
            print("No tools available.")
            return
            
        print("\n=== Available Tools ===")
        for tool_name, info in tools_info.items():
            print(f"{tool_name}:")
            print(f"  Description: {info['description']}")
            print(f"  Capabilities: {', '.join(info['capabilities'])}")
            print()
            
    def handle_dice_roll(self, args: List[str]) -> None:
        """Handle dice rolling commands.
        
        Args:
            args: Command arguments
        """
        if not args:
            print("Usage: roll <dice_notation> (e.g., roll 1d20+5)")
            return
            
        # Check for advantage/disadvantage
        if args[0].lower() in ['advantage', 'adv']:
            if len(args) < 2:
                print("Usage: roll advantage <dice_notation>")
                return
            dice_notation = args[1]
            command = "advantage"
        elif args[0].lower() in ['disadvantage', 'dis']:
            if len(args) < 2:
                print("Usage: roll disadvantage <dice_notation>")
                return
            dice_notation = args[1]
            command = "disadvantage"
        else:
            dice_notation = args[0]
            command = "roll"
            
        try:
            result = self.tool_manager.execute_tool("dice_roller", command, dice=dice_notation)
            
            if 'error' in result:
                print(f"Dice roll error: {result['error']}")
            else:
                print(f"🎲 {result['details']}")
                
        except Exception as e:
            print(f"Error rolling dice: {e}")
            
    def handle_generation(self, args: List[str]) -> None:
        """Handle content generation commands.
        
        Args:
            args: Command arguments
        """
        if not args:
            print("Usage: generate <type> [options]")
            print("Types: room, encounter, dungeon")
            return
            
        gen_type = args[0].lower()
        
        if gen_type == "room":
            self.generate_room(args[1:])
        elif gen_type == "encounter":
            self.generate_encounter(args[1:])
        elif gen_type == "dungeon":
            self.generate_dungeon(args[1:])
        else:
            print(f"Unknown generation type: {gen_type}")
            print("Available types: room, encounter, dungeon")
            
    def generate_room(self, args: List[str]) -> None:
        """Generate a room."""
        # Parse key=value arguments
        kwargs = {}
        for arg in args:
            if '=' in arg:
                key, value = arg.split('=', 1)
                kwargs[key] = value
                
        try:
            result = self.tool_manager.execute_tool("room_generator", "generate_room", **kwargs)
            
            if 'error' in result:
                print(f"Generation error: {result['error']}")
            else:
                self.display_room(result)
                
        except Exception as e:
            print(f"Error generating room: {e}")
            
    def generate_encounter(self, args: List[str]) -> None:
        """Generate an encounter."""
        kwargs = {}
        for arg in args:
            if '=' in arg:
                key, value = arg.split('=', 1)
                # Convert numeric values
                if value.isdigit():
                    value = int(value)
                kwargs[key] = value
                
        try:
            result = self.tool_manager.execute_tool("room_generator", "generate_encounter", **kwargs)
            self.display_encounter(result)
                
        except Exception as e:
            print(f"Error generating encounter: {e}")
            
    def generate_dungeon(self, args: List[str]) -> None:
        """Generate a dungeon."""
        kwargs = {}
        for arg in args:
            if '=' in arg:
                key, value = arg.split('=', 1)
                if value.isdigit():
                    value = int(value)
                kwargs[key] = value
                
        try:
            result = self.tool_manager.execute_tool("room_generator", "generate_dungeon", **kwargs)
            self.display_dungeon(result)
                
        except Exception as e:
            print(f"Error generating dungeon: {e}")
            
    def display_room(self, room_data: Dict[str, Any]) -> None:
        """Display generated room information."""
        print(f"\n🏰 Generated Room ({room_data.get('type', 'unknown')})")
        print("=" * 40)
        
        # Basic info
        if 'size' in room_data:
            print(f"Size: {room_data['size']}")
        if 'shape' in room_data:
            print(f"Shape: {room_data['shape']}")
        if 'dimensions' in room_data:
            dims = room_data['dimensions']
            print(f"Dimensions: {dims.get('width', '?')} x {dims.get('length', '?')} ft")
        if 'ceiling_height' in room_data:
            print(f"Ceiling: {room_data['ceiling_height']}")
        if 'exits' in room_data:
            print(f"Exits: {room_data['exits']}")
        if 'lighting' in room_data:
            print(f"Lighting: {room_data['lighting']}")
        if 'condition' in room_data:
            print(f"Condition: {room_data['condition']}")
            
        # Features
        if 'features' in room_data and room_data['features']:
            print("\nFeatures:")
            for feature in room_data['features']:
                print(f"  • {feature}")
                
        # Treasure
        if 'treasure' in room_data:
            print(f"\nTreasure: {room_data['treasure']}")
            
        print()
        
    def display_encounter(self, encounter_data: Dict[str, Any]) -> None:
        """Display generated encounter information."""
        enc_type = encounter_data.get('type', 'unknown')
        print(f"\n⚔️ Generated Encounter ({enc_type.title()})")
        print("=" * 40)
        
        print(f"Difficulty: {encounter_data.get('difficulty', 'unknown')}")
        
        if 'description' in encounter_data:
            print(f"\nDescription: {encounter_data['description']}")
            
        if enc_type == 'combat':
            monsters = encounter_data.get('monsters', [])
            for monster in monsters:
                count = monster.get('count', 1)
                name = monster.get('name', 'Unknown')
                cr = monster.get('cr', '?')
                print(f"\nMonsters: {count}x {name} (CR {cr})")
                
            if 'tactics' in encounter_data:
                print(f"Tactics: {encounter_data['tactics']}")
                
        elif enc_type == 'trap':
            print(f"Trap: {encounter_data.get('name', 'Unknown')}")
            print(f"Trigger DC: {encounter_data.get('trigger_dc', '?')}")
            print(f"Damage: {encounter_data.get('damage', 'None')}")
            
        elif enc_type == 'puzzle':
            print(f"Puzzle: {encounter_data.get('name', 'Unknown')}")
            print(f"Solution: {encounter_data.get('solution', 'Unknown')}")
            if 'hint' in encounter_data:
                print(f"Hint: {encounter_data['hint']}")
                
        elif enc_type == 'social':
            print(f"NPC: {encounter_data.get('name', 'Unknown')}")
            print(f"Goal: {encounter_data.get('goal', 'Unknown')}")
            print(f"Attitude: {encounter_data.get('attitude', 'Unknown')}")
            
        print()
        
    def display_dungeon(self, dungeon_data: Dict[str, Any]) -> None:
        """Display generated dungeon information."""
        print(f"\n🏰 Generated Dungeon")
        print("=" * 40)
        
        print(f"Theme: {dungeon_data.get('theme', 'unknown')}")
        print(f"Rooms: {dungeon_data.get('room_count', 0)}")
        
        if 'description' in dungeon_data:
            print(f"Description: {dungeon_data['description']}")
            
        rooms = dungeon_data.get('rooms', [])
        if rooms:
            print(f"\nRoom Overview:")
            for i, room in enumerate(rooms, 1):
                room_type = room.get('type', 'unknown')
                room_size = room.get('size', 'unknown')
                print(f"  {i}. {room_type.title()} ({room_size})")
                
        print()
        
    def execute_tool_command(self, command: str, args: List[str]) -> None:
        """Try to execute a command as a tool.
        
        Args:
            command: Command name
            args: Command arguments
        """
        # Check if any tool has this capability
        matching_tools = self.tool_manager.find_tools_with_capability(command)
        
        if not matching_tools:
            print(f"Unknown command: {command}")
            print("Type 'help' for available commands.")
            return
            
        # Use the first matching tool
        tool_name = matching_tools[0]
        
        try:
            # Parse arguments into kwargs
            kwargs = {}
            for arg in args:
                if '=' in arg:
                    key, value = arg.split('=', 1)
                    kwargs[key] = value
                    
            result = self.tool_manager.execute_tool(tool_name, command, **kwargs)
            print(result)
            
        except Exception as e:
            print(f"Error executing {command}: {e}")
            
    def handle_character_command(self, args: List[str]) -> None:
        """Handle character creation commands.
        
        Args:
            args: Command arguments
        """
        if not args:
            print("Usage: character <command> [options]")
            print("Commands: create, npc, stats")
            return
            
        char_command = args[0].lower()
        char_args = args[1:]
        
        # Parse key=value arguments
        kwargs = {}
        for arg in char_args:
            if '=' in arg:
                key, value = arg.split('=', 1)
                # Convert numeric values
                if value.isdigit():
                    value = int(value)
                kwargs[key] = value
                
        try:
            if char_command == "create":
                result = self.tool_manager.execute_tool("character_creator", "generate_character", **kwargs)
                self.display_character(result)
            elif char_command == "npc":
                result = self.tool_manager.execute_tool("character_creator", "generate_npc", **kwargs)
                self.display_character(result)
            elif char_command == "stats":
                result = self.tool_manager.execute_tool("character_creator", "roll_stats", **kwargs)
                self.display_stats(result)
            else:
                print(f"Unknown character command: {char_command}")
                print("Available commands: create, npc, stats")
                
        except Exception as e:
            print(f"Error with character command: {e}")
            
    def handle_dungeon_command(self, args: List[str]) -> None:
        """Handle dungeon creation commands.
        
        Args:
            args: Command arguments
        """
        if not args:
            print("Usage: dungeon <command> [options]")
            print("Commands: create, layout, boss")
            return
            
        dungeon_command = args[0].lower()
        dungeon_args = args[1:]
        
        # Parse key=value arguments
        kwargs = {}
        for arg in dungeon_args:
            if '=' in arg:
                key, value = arg.split('=', 1)
                # Convert numeric values
                if value.isdigit():
                    value = int(value)
                kwargs[key] = value
                
        try:
            if dungeon_command == "create":
                result = self.tool_manager.execute_tool("dungeon_architect", "create_dungeon", **kwargs)
                self.display_generated_dungeon(result)
            elif dungeon_command == "layout":
                result = self.tool_manager.execute_tool("dungeon_architect", "design_layout", **kwargs)
                self.display_layout(result)
            elif dungeon_command == "boss":
                result = self.tool_manager.execute_tool("dungeon_architect", "generate_boss", **kwargs)
                self.display_boss(result)
            else:
                print(f"Unknown dungeon command: {dungeon_command}")
                print("Available commands: create, layout, boss")
                
        except Exception as e:
            print(f"Error with dungeon command: {e}")
            
    def display_character(self, character_data: Dict[str, Any]) -> None:
        """Display generated character information."""
        if 'error' in character_data:
            print(f"Character generation error: {character_data['error']}")
            return
            
        print(f"\n🧙 Generated Character")
        print("=" * 40)
        
        # Basic info
        name = character_data.get('name', 'Unnamed')
        race = character_data.get('race', {}).get('name', 'Unknown')
        char_class = character_data.get('class', {}).get('name', 'Unknown')
        level = character_data.get('level', 1)
        
        print(f"Name: {name}")
        print(f"Race: {race}")
        print(f"Class: {char_class}")
        print(f"Level: {level}")
        
        # Stats
        final_stats = character_data.get('stats', {}).get('final_scores', {})
        if final_stats:
            print(f"\nAbility Scores:")
            for ability, score in final_stats.items():
                modifier = (score - 10) // 2
                mod_str = f"+{modifier}" if modifier >= 0 else str(modifier)
                print(f"  {ability.title()}: {score} ({mod_str})")
                
        # Combat stats
        hp = character_data.get('hit_points')
        ac = character_data.get('armor_class')
        if hp is not None:
            print(f"\nHit Points: {hp}")
        if ac is not None:
            print(f"Armor Class: {ac}")
            
        # Features and traits
        traits = character_data.get('traits', [])
        if traits:
            print(f"\nRacial Traits:")
            for trait in traits:
                print(f"  • {trait}")
                
        # NPC info
        if character_data.get('npc'):
            role = character_data.get('role', 'Generic')
            print(f"\nNPC Role: {role}")
            
        print()
        
    def display_stats(self, stats_data: Dict[str, Any]) -> None:
        """Display ability scores result."""
        if 'error' in stats_data:
            print(f"Stats generation error: {stats_data['error']}")
            return
            
        print(f"\n🎲 Ability Scores ({stats_data.get('method', 'unknown')})")
        print("=" * 40)
        
        scores = stats_data.get('scores', {})
        total = stats_data.get('total', 0)
        
        for ability, score in scores.items():
            modifier = (score - 10) // 2
            mod_str = f"+{modifier}" if modifier >= 0 else str(modifier)
            print(f"{ability.title()}: {score} ({mod_str})")
            
        print(f"\nTotal: {total}")
        print()
        
    def display_generated_dungeon(self, dungeon_data: Dict[str, Any]) -> None:
        """Display generated dungeon from dungeon architect."""
        if 'error' in dungeon_data:
            print(f"Dungeon generation error: {dungeon_data['error']}")
            return
            
        print(f"\n🏰 Generated Dungeon")
        print("=" * 40)
        
        theme = dungeon_data.get('theme', 'unknown')
        room_count = dungeon_data.get('room_count', 0)
        party_level = dungeon_data.get('party_level', 1)
        
        print(f"Theme: {theme.replace('_', ' ').title()}")
        print(f"Rooms: {room_count}")
        print(f"Party Level: {party_level}")
        
        # Theme description
        theme_data = dungeon_data.get('theme_data', {})
        description = theme_data.get('description', '')
        if description:
            print(f"Description: {description}")
            
        # Room overview
        rooms = dungeon_data.get('rooms', [])
        if rooms:
            print(f"\nRoom Overview:")
            for room in rooms:
                room_id = room.get('id', 'unknown')
                purpose = room.get('purpose', 'unknown')
                size = room.get('size', 'medium')
                print(f"  {room_id}: {purpose.title()} ({size})")
                
                # Show encounters
                if 'encounter' in room:
                    enc = room['encounter']
                    enc_type = enc.get('type', 'unknown')
                    if enc_type == 'boss':
                        enemies = enc.get('enemies', ['Unknown Boss'])
                        print(f"    Boss: {', '.join(enemies)}")
                    elif enc_type == 'combat':
                        enemies = enc.get('enemies', ['Unknown'])
                        print(f"    Enemies: {', '.join(enemies)}")
                        
                # Show treasure
                if room.get('has_treasure'):
                    treasure_level = room.get('treasure_level', 'medium')
                    print(f"    Treasure: {treasure_level}")
                    
        # Boss room
        boss_room = dungeon_data.get('boss_room')
        if boss_room:
            print(f"\nBoss Room: {boss_room}")
            
        # Secret rooms
        secret_rooms = dungeon_data.get('secret_rooms', [])
        if secret_rooms:
            print(f"Secret Rooms: {', '.join(secret_rooms)}")
            
        print()
        
    def display_layout(self, layout_data: Dict[str, Any]) -> None:
        """Display dungeon layout information."""
        if 'error' in layout_data:
            print(f"Layout generation error: {layout_data['error']}")
            return
            
        print(f"\n🗺️ Dungeon Layout")
        print("=" * 40)
        
        layout_type = layout_data.get('layout_type', 'unknown')
        complexity = layout_data.get('complexity', 'unknown')
        room_count = layout_data.get('room_count', 0)
        
        print(f"Type: {layout_type.title()}")
        print(f"Complexity: {complexity.title()}")
        print(f"Rooms: {room_count}")
        
        description = layout_data.get('description', '')
        if description:
            print(f"Description: {description}")
            
        print()
        
    def display_boss(self, boss_data: Dict[str, Any]) -> None:
        """Display boss encounter information."""
        if 'error' in boss_data:
            print(f"Boss generation error: {boss_data['error']}")
            return
            
        print(f"\n👹 Boss Encounter")
        print("=" * 40)
        
        boss_type = boss_data.get('boss_type', 'unknown')
        level = boss_data.get('level', 1)
        theme = boss_data.get('theme', 'generic')
        
        print(f"Boss: {boss_type.replace('_', ' ').title()}")
        print(f"Level: {level}")
        print(f"Theme: {theme.replace('_', ' ').title()}")
        
        description = boss_data.get('description', '')
        if description:
            print(f"Description: {description}")
            
        abilities = boss_data.get('special_abilities', [])
        if abilities:
            print(f"Special Abilities: {', '.join(abilities)}")
            
        treasure = boss_data.get('treasure', '')
        if treasure:
            print(f"Treasure: {treasure}")
            
        print()