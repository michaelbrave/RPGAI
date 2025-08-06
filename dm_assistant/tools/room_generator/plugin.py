"""Room generation tool plugin for the DM Assistant."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from dm_assistant.tools.tool_manager import DMTool


class RoomGenerator(DMTool):
    """Generate dungeon rooms using templates."""

    def __init__(self):
        """Initialize the room generator tool."""
        super().__init__()
        self.name = "room_generator"
        self.description = "Generate random dungeon rooms, encounters, and features"
        self.capabilities = ["generate_room", "generate_encounter", "list_templates", "generate_dungeon"]
        
        # Load templates
        self.templates_path = Path(__file__).parent / 'templates'
        self.templates = {}
        self._load_templates()
        
    def _load_templates(self) -> None:
        """Load all room templates."""
        if not self.templates_path.exists():
            print(f"Warning: Templates directory not found: {self.templates_path}")
            return
            
        for template_file in self.templates_path.glob("*.json"):
            try:
                with open(template_file, 'r', encoding='utf-8') as f:
                    template_data = json.load(f)
                    template_id = template_file.stem
                    self.templates[template_id] = template_data
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading template {template_file}: {e}")
                
    def execute(self, command: str, **kwargs) -> Any:
        """Execute a room generation command.
        
        Args:
            command: The command to execute
            **kwargs: Additional arguments
            
        Returns:
            Generation result
        """
        if command == "generate_room":
            room_type = kwargs.get('type', 'any')
            size = kwargs.get('size', 'any')
            return self.generate_room(room_type, size)
            
        elif command == "generate_encounter":
            difficulty = kwargs.get('difficulty', 'medium')
            party_level = kwargs.get('party_level', 1)
            return self.generate_encounter(difficulty, party_level)
            
        elif command == "list_templates":
            return self.list_available_templates()
            
        elif command == "generate_dungeon":
            rooms = kwargs.get('rooms', 5)
            theme = kwargs.get('theme', 'generic')
            return self.generate_dungeon(rooms, theme)
            
        else:
            raise ValueError(f"Unknown command: {command}")
            
    def generate_room(self, room_type: str = 'any', size: str = 'any') -> Dict[str, Any]:
        """Generate a random room.
        
        Args:
            room_type: Type of room to generate ('chamber', 'corridor', 'entrance', etc.)
            size: Size of room ('small', 'medium', 'large', 'any')
            
        Returns:
            Generated room data
        """
        if 'rooms' not in self.templates:
            return {'error': 'Room templates not loaded'}
            
        rooms_template = self.templates['rooms']
        
        # Get available room types
        available_types = list(rooms_template.get('types', {}).keys())
        if room_type == 'any' or room_type not in available_types:
            import random
            room_type = random.choice(available_types)
            
        room_config = rooms_template['types'][room_type]
        
        # Generate room
        from dm_assistant.core.world_forge import WorldForge
        forge = WorldForge(self.templates_path)
        
        constraints = {}
        if size != 'any':
            constraints['size'] = size
            
        # Generate base room
        room_data = forge._generate_from_template(room_config, constraints)
        
        # Add metadata
        room_data['type'] = room_type
        room_data['generated_by'] = 'room_generator'
        
        return room_data
        
    def generate_encounter(self, difficulty: str = 'medium', party_level: int = 1) -> Dict[str, Any]:
        """Generate a random encounter.
        
        Args:
            difficulty: Encounter difficulty ('easy', 'medium', 'hard', 'deadly')
            party_level: Average party level
            
        Returns:
            Generated encounter data
        """
        if 'encounters' not in self.templates:
            return {'error': 'Encounter templates not loaded'}
            
        encounters_template = self.templates['encounters']
        
        # Simple encounter generation based on party level and difficulty
        import random
        
        # Base encounter types
        encounter_types = ['combat', 'trap', 'puzzle', 'social']
        encounter_type = random.choice(encounter_types)
        
        if encounter_type == 'combat':
            return self._generate_combat_encounter(difficulty, party_level)
        elif encounter_type == 'trap':
            return self._generate_trap_encounter(difficulty, party_level)
        elif encounter_type == 'puzzle':
            return self._generate_puzzle_encounter(difficulty)
        else:
            return self._generate_social_encounter(difficulty)
            
    def _generate_combat_encounter(self, difficulty: str, party_level: int) -> Dict[str, Any]:
        """Generate a combat encounter."""
        import random
        
        # Simple monster selection based on level
        cr_ranges = {
            1: ['1/8', '1/4', '1/2'],
            2: ['1/4', '1/2', '1'],
            3: ['1/2', '1', '2'],
            4: ['1', '2', '3'],
            5: ['2', '3', '4']
        }
        
        level_range = min(party_level, 5)
        available_crs = cr_ranges.get(level_range, ['1/4', '1/2', '1'])
        
        monsters = [
            {'name': 'Goblin', 'cr': '1/4', 'count': random.randint(2, 4)},
            {'name': 'Orc', 'cr': '1/2', 'count': random.randint(1, 3)},
            {'name': 'Skeleton', 'cr': '1/4', 'count': random.randint(2, 6)},
            {'name': 'Zombie', 'cr': '1/4', 'count': random.randint(1, 4)},
            {'name': 'Wolf', 'cr': '1/4', 'count': random.randint(1, 3)},
            {'name': 'Bandit', 'cr': '1/8', 'count': random.randint(3, 6)}
        ]
        
        # Filter by appropriate CR
        suitable_monsters = [m for m in monsters if m['cr'] in available_crs]
        chosen_monster = random.choice(suitable_monsters) if suitable_monsters else monsters[0]
        
        # Adjust count based on difficulty
        multipliers = {'easy': 0.5, 'medium': 1.0, 'hard': 1.5, 'deadly': 2.0}
        multiplier = multipliers.get(difficulty, 1.0)
        chosen_monster['count'] = max(1, int(chosen_monster['count'] * multiplier))
        
        return {
            'type': 'combat',
            'difficulty': difficulty,
            'party_level': party_level,
            'monsters': [chosen_monster],
            'description': f"A group of {chosen_monster['count']} {chosen_monster['name'].lower()}{'s' if chosen_monster['count'] > 1 else ''} {'block' if chosen_monster['count'] > 1 else 'blocks'} your path.",
            'tactics': "The creatures attack aggressively, using simple tactics."
        }
        
    def _generate_trap_encounter(self, difficulty: str, party_level: int) -> Dict[str, Any]:
        """Generate a trap encounter."""
        import random
        
        trap_types = [
            {'name': 'Pit Trap', 'damage': '1d6', 'dc': 12},
            {'name': 'Poison Dart', 'damage': '1d4+2', 'dc': 13},
            {'name': 'Falling Block', 'damage': '2d6', 'dc': 14},
            {'name': 'Spike Trap', 'damage': '1d8+1', 'dc': 12},
            {'name': 'Net Trap', 'damage': '0', 'dc': 11}
        ]
        
        trap = random.choice(trap_types)
        
        # Adjust DC and damage based on difficulty and level
        dc_mod = {'easy': -2, 'medium': 0, 'hard': +2, 'deadly': +4}
        trap['dc'] += dc_mod.get(difficulty, 0) + (party_level - 1)
        
        return {
            'type': 'trap',
            'difficulty': difficulty,
            'party_level': party_level,
            'name': trap['name'],
            'trigger_dc': max(8, trap['dc']),
            'damage': trap['damage'],
            'description': f"A {trap['name'].lower()} is hidden here. DC {trap['dc']} to detect.",
            'trigger': "Triggered when someone steps on the pressure plate."
        }
        
    def _generate_puzzle_encounter(self, difficulty: str) -> Dict[str, Any]:
        """Generate a puzzle encounter."""
        import random
        
        puzzles = [
            {
                'name': 'Riddle Door',
                'description': 'An ancient door with a riddle carved into its surface.',
                'solution': 'Answer the riddle correctly',
                'hint': 'The answer relates to the dungeon theme'
            },
            {
                'name': 'Symbol Lock',
                'description': 'A mechanism with rotating symbols that must be aligned.',
                'solution': 'Align symbols in the correct sequence',
                'hint': 'Clues are hidden elsewhere in the room'
            },
            {
                'name': 'Weighted Floor',
                'description': 'Floor tiles that must be stepped on in the right order.',
                'solution': 'Step on tiles in the correct pattern',
                'hint': 'The pattern might be musical or mathematical'
            }
        ]
        
        puzzle = random.choice(puzzles)
        
        return {
            'type': 'puzzle',
            'difficulty': difficulty,
            'name': puzzle['name'],
            'description': puzzle['description'],
            'solution': puzzle['solution'],
            'hint': puzzle['hint'],
            'time_limit': '10 minutes' if difficulty in ['hard', 'deadly'] else 'None'
        }
        
    def _generate_social_encounter(self, difficulty: str) -> Dict[str, Any]:
        """Generate a social encounter."""
        import random
        
        encounters = [
            {
                'name': 'Desperate Merchant',
                'description': 'A merchant trapped by monsters offers to trade information for rescue.',
                'goal': 'Negotiate a fair deal',
                'attitude': 'Desperate but grateful'
            },
            {
                'name': 'Suspicious Guards',
                'description': 'Guards question your presence and intentions.',
                'goal': 'Convince them you belong here',
                'attitude': 'Suspicious and hostile'
            },
            {
                'name': 'Rival Adventurers',
                'description': 'Another party of adventurers claims this area first.',
                'goal': 'Resolve the territorial dispute',
                'attitude': 'Competitive but reasonable'
            }
        ]
        
        encounter = random.choice(encounters)
        
        return {
            'type': 'social',
            'difficulty': difficulty,
            'name': encounter['name'],
            'description': encounter['description'],
            'goal': encounter['goal'],
            'attitude': encounter['attitude'],
            'dc_suggestion': f"DC {12 + (['easy', 'medium', 'hard', 'deadly'].index(difficulty) * 2)} Persuasion/Deception/Intimidation"
        }
        
    def generate_dungeon(self, num_rooms: int = 5, theme: str = 'generic') -> Dict[str, Any]:
        """Generate a small dungeon with connected rooms.
        
        Args:
            num_rooms: Number of rooms to generate
            theme: Dungeon theme
            
        Returns:
            Complete dungeon data
        """
        rooms = []
        connections = []
        
        for i in range(num_rooms):
            room_types = ['chamber', 'corridor', 'entrance'] if i == 0 else ['chamber', 'corridor']
            room_type = 'entrance' if i == 0 else room_types[i % len(room_types)]
            
            room = self.generate_room(room_type)
            room['id'] = f"room_{i+1}"
            rooms.append(room)
            
            # Create connections (simple linear for now)
            if i > 0:
                connections.append({
                    'from': f"room_{i}",
                    'to': f"room_{i+1}",
                    'type': 'passage'
                })
                
        return {
            'theme': theme,
            'room_count': num_rooms,
            'rooms': rooms,
            'connections': connections,
            'description': f"A {num_rooms}-room {theme} dungeon with interconnected chambers and passages."
        }
        
    def list_available_templates(self) -> Dict[str, Any]:
        """List all available templates.
        
        Returns:
            Dictionary of available templates
        """
        template_info = {}
        for template_id, template_data in self.templates.items():
            template_info[template_id] = {
                'description': template_data.get('description', 'No description'),
                'types': list(template_data.keys()) if isinstance(template_data, dict) else []
            }
            
        return {
            'available_templates': template_info,
            'template_count': len(self.templates)
        }
        
    def get_help(self) -> str:
        """Return detailed help for the room generator.
        
        Returns:
            Help text
        """
        help_text = super().get_help()
        help_text += "\nUsage Examples:\n"
        help_text += "  generate_room type=chamber size=large\n"
        help_text += "  generate_encounter difficulty=hard party_level=3\n"
        help_text += "  generate_dungeon rooms=8 theme=crypt\n"
        help_text += "  list_templates\n"
        
        return help_text