"""Advanced dungeon creation tool plugin for the DM Assistant."""

import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional

from dm_assistant.tools.tool_manager import DMTool


class DungeonArchitect(DMTool):
    """Create complete dungeons with themes, intelligent layouts, treasure placement, and encounters."""

    def __init__(self):
        """Initialize the dungeon architect tool."""
        super().__init__()
        self.name = "dungeon_architect"
        self.description = "Generate complete themed dungeons with intelligent layouts and encounters"
        self.capabilities = ["create_dungeon", "design_layout", "place_treasures", "populate_encounters", "generate_boss"]
        
        # Load templates and configuration
        self.templates_path = Path(__file__).parent / 'templates'
        self.config = self._load_config()
        self.themes = self._load_themes()
        self.layouts = self._load_layouts()
        
        # Tool dependencies
        self.room_generator = None
        self.dice_roller = None
        self.character_creator = None
        
    def _load_config(self) -> Dict[str, Any]:
        """Load dungeon generation configuration."""
        config_path = Path(__file__).parent / 'data.json'
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading dungeon config: {e}")
                
        # Default configuration
        return {
            "default_parameters": {
                "min_rooms": 3,
                "max_rooms": 20,
                "default_rooms": 8
            }
        }
        
    def _load_themes(self) -> Dict[str, Any]:
        """Load dungeon themes."""
        themes_path = self.templates_path / 'themes.json'
        if themes_path.exists():
            try:
                with open(themes_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('themes', {})
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading themes: {e}")
        return {}
        
    def _load_layouts(self) -> Dict[str, Any]:
        """Load layout templates."""
        layouts_path = self.templates_path / 'layouts.json'
        if layouts_path.exists():
            try:
                with open(layouts_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('layout_types', {})
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading layouts: {e}")
        return {}
        
    def set_dependencies(self, room_generator=None, dice_roller=None, character_creator=None):
        """Set tool dependencies for integration."""
        self.room_generator = room_generator
        self.dice_roller = dice_roller
        self.character_creator = character_creator
        
    def execute(self, command: str, **kwargs) -> Any:
        """Execute a dungeon creation command.
        
        Args:
            command: The command to execute
            **kwargs: Additional arguments
            
        Returns:
            Dungeon creation result
        """
        if command == "create_dungeon":
            theme = kwargs.get('theme', 'random')
            rooms = kwargs.get('rooms', 8)
            party_level = kwargs.get('party_level', 1)
            layout = kwargs.get('layout', 'branching')
            return self.create_dungeon(theme, rooms, party_level, layout)
            
        elif command == "design_layout":
            layout_type = kwargs.get('type', 'branching')
            complexity = kwargs.get('complexity', 'medium')
            room_count = kwargs.get('rooms', 8)
            return self.design_layout(layout_type, complexity, room_count)
            
        elif command == "place_treasures":
            dungeon = kwargs.get('dungeon', {})
            treasure_level = kwargs.get('treasures', 'medium')
            return self.place_treasures(dungeon, treasure_level)
            
        elif command == "populate_encounters":
            dungeon = kwargs.get('dungeon', {})
            difficulty = kwargs.get('encounters', 'balanced')
            party_level = kwargs.get('party_level', 1)
            return self.populate_encounters(dungeon, difficulty, party_level)
            
        elif command == "generate_boss":
            theme = kwargs.get('theme', 'generic')
            level = kwargs.get('level', 5)
            return self.generate_boss(theme, level)
            
        else:
            raise ValueError(f"Unknown command: {command}")
            
    def create_dungeon(self, theme: str = 'random', rooms: int = 8, 
                      party_level: int = 1, layout: str = 'branching') -> Dict[str, Any]:
        """Generate complete themed dungeon.
        
        Args:
            theme: Dungeon theme or 'random'
            rooms: Number of rooms to generate
            party_level: Average party level for scaling
            layout: Layout type
            
        Returns:
            Complete dungeon data
        """
        try:
            # Select theme
            if theme == 'random' or theme not in self.themes:
                theme = random.choice(list(self.themes.keys()))
                
            theme_data = self.themes[theme]
            
            # Design layout
            layout_result = self.design_layout(layout, 'medium', rooms)
            if 'error' in layout_result:
                return layout_result
                
            # Generate themed rooms using layout
            dungeon_rooms = []
            for i, room_spec in enumerate(layout_result['rooms']):
                # Generate base room using room_generator if available
                if self.room_generator:
                    room_types = theme_data.get('common_rooms', ['chamber'])
                    room_type = random.choice(room_types)
                    base_room = self.room_generator.execute('generate_room', type=room_type)
                else:
                    # Fallback room generation
                    base_room = self._generate_fallback_room(room_spec, theme_data)
                    
                # Apply theme to room
                themed_room = self._apply_theme_to_room(base_room, theme_data, room_spec)
                themed_room['id'] = f"room_{i+1}"
                themed_room['purpose'] = room_spec.get('purpose', 'exploration')
                
                dungeon_rooms.append(themed_room)
                
            # Create complete dungeon
            dungeon = {
                'theme': theme,
                'theme_data': theme_data,
                'layout': layout_result['layout_type'],
                'party_level': party_level,
                'room_count': len(dungeon_rooms),
                'rooms': dungeon_rooms,
                'connections': layout_result['connections'],
                'entrance': layout_result.get('entrance', 'room_1'),
                'boss_room': self._identify_boss_room(dungeon_rooms),
                'treasure_rooms': self._identify_treasure_rooms(dungeon_rooms),
                'secret_rooms': self._identify_secret_rooms(dungeon_rooms),
                'generated_by': 'dungeon_architect'
            }
            
            # Add encounters and treasures
            dungeon = self.populate_encounters(dungeon, 'balanced', party_level)
            dungeon = self.place_treasures(dungeon, 'medium')
            
            return dungeon
            
        except Exception as e:
            return {'error': f"Dungeon creation failed: {str(e)}"}
            
    def design_layout(self, layout_type: str = 'branching', complexity: str = 'medium', 
                     room_count: int = 8) -> Dict[str, Any]:
        """Create intelligent room connections.
        
        Args:
            layout_type: Type of layout ('linear', 'branching', 'hub', 'maze', 'loop')
            complexity: Layout complexity ('simple', 'medium', 'complex')
            room_count: Number of rooms
            
        Returns:
            Layout design with connections
        """
        if layout_type not in self.layouts:
            layout_type = 'branching'
            
        layout_config = self.layouts[layout_type]
        
        # Generate room specifications
        rooms = []
        connections = []
        
        # Create entrance room
        rooms.append({
            'id': 0,
            'purpose': 'entrance',
            'required': True,
            'position': 'start'
        })
        
        # Create main rooms based on layout type
        if layout_type == 'linear':
            connections = self._create_linear_layout(rooms, room_count)
        elif layout_type == 'branching':
            connections = self._create_branching_layout(rooms, room_count, layout_config)
        elif layout_type == 'hub':
            connections = self._create_hub_layout(rooms, room_count)
        elif layout_type == 'maze':
            connections = self._create_maze_layout(rooms, room_count, layout_config)
        elif layout_type == 'loop':
            connections = self._create_loop_layout(rooms, room_count)
            
        # Add boss room at the end
        boss_room_id = len(rooms)
        rooms.append({
            'id': boss_room_id,
            'purpose': 'boss',
            'required': True,
            'position': 'end',
            'size': 'large'
        })
        
        # Connect boss room to layout
        connections.append({
            'from': f"room_{boss_room_id - 1}",
            'to': f"room_{boss_room_id + 1}",
            'type': 'locked_door',
            'description': 'Heavy iron door with ominous carvings'
        })
        
        # Add secret rooms based on layout config
        secret_chance = layout_config.get('secret_room_chance', 0.2)
        if random.random() < secret_chance:
            secret_room_id = len(rooms)
            rooms.append({
                'id': secret_room_id,
                'purpose': 'secret',
                'hidden': True,
                'treasure_chance': 0.8
            })
            
            # Connect secret room to a random main room
            main_room = random.choice([r for r in rooms if r['purpose'] not in ['secret', 'boss']])
            connections.append({
                'from': f"room_{main_room['id'] + 1}",
                'to': f"room_{secret_room_id + 1}",
                'type': 'secret_door',
                'description': 'Hidden behind a bookshelf',
                'hidden': True
            })
            
        return {
            'layout_type': layout_type,
            'complexity': complexity,
            'room_count': len(rooms),
            'rooms': rooms,
            'connections': connections,
            'entrance': 'room_1',
            'description': f"A {complexity} {layout_type} layout with {len(rooms)} rooms"
        }
        
    def _create_branching_layout(self, rooms: List[Dict], room_count: int, config: Dict) -> List[Dict]:
        """Create a branching layout with multiple paths."""
        connections = []
        branch_chance = config.get('branch_chance', 0.4)
        
        # Create main path
        for i in range(1, room_count - 1):
            purpose = self._select_room_purpose(i, room_count)
            rooms.append({
                'id': i,
                'purpose': purpose,
                'branch_level': 0
            })
            
            # Connect to previous room
            connections.append({
                'from': f"room_{i}",
                'to': f"room_{i + 1}",
                'type': 'door',
                'description': 'Wooden door'
            })
            
            # Random chance to create branch
            if random.random() < branch_chance and i < room_count - 2:
                branch_room_id = len(rooms)
                purpose = random.choice(['treasure', 'encounter', 'trap', 'empty'])
                rooms.append({
                    'id': branch_room_id,
                    'purpose': purpose,
                    'branch_level': 1,
                    'dead_end': True
                })
                
                connections.append({
                    'from': f"room_{i + 1}",
                    'to': f"room_{branch_room_id + 1}",
                    'type': random.choice(['door', 'archway']),
                    'description': 'Side passage'
                })
                
        return connections
        
    def _create_linear_layout(self, rooms: List[Dict], room_count: int) -> List[Dict]:
        """Create a simple linear layout."""
        connections = []
        
        for i in range(1, room_count - 1):
            purpose = self._select_room_purpose(i, room_count)
            rooms.append({
                'id': i,
                'purpose': purpose
            })
            
            connections.append({
                'from': f"room_{i}",
                'to': f"room_{i + 1}",
                'type': 'corridor',
                'description': f"Corridor leading {'deeper' if i > room_count // 2 else 'forward'}"
            })
            
        return connections
        
    def _create_hub_layout(self, rooms: List[Dict], room_count: int) -> List[Dict]:
        """Create a hub layout with central room."""
        connections = []
        
        # Central hub room
        hub_id = 1
        rooms.append({
            'id': hub_id,
            'purpose': 'hub',
            'size': 'large',
            'description': 'Central chamber with multiple exits'
        })
        
        # Connect entrance to hub
        connections.append({
            'from': 'room_1',
            'to': 'room_2',
            'type': 'archway',
            'description': 'Wide entrance to central chamber'
        })
        
        # Create spoke rooms
        for i in range(2, room_count - 1):
            purpose = self._select_room_purpose(i, room_count)
            rooms.append({
                'id': i,
                'purpose': purpose,
                'spoke': True
            })
            
            # Connect each spoke to hub
            connections.append({
                'from': 'room_2',  # Hub room
                'to': f"room_{i + 1}",
                'type': random.choice(['door', 'archway', 'corridor']),
                'description': f"Path to the {purpose} area"
            })
            
        return connections
        
    def _create_maze_layout(self, rooms: List[Dict], room_count: int, config: Dict) -> List[Dict]:
        """Create a complex maze-like layout."""
        connections = []
        
        # Create grid-like structure with multiple interconnections
        for i in range(1, room_count - 1):
            purpose = self._select_room_purpose(i, room_count)
            rooms.append({
                'id': i,
                'purpose': purpose,
                'maze_room': True
            })
            
            # Connect to previous room
            if i > 1:
                connections.append({
                    'from': f"room_{i}",
                    'to': f"room_{i + 1}",
                    'type': 'corridor',
                    'description': 'Winding passage'
                })
                
            # Add extra connections for maze complexity
            if i > 2 and random.random() < 0.3:
                target_room = random.randint(1, i - 1)
                connections.append({
                    'from': f"room_{i + 1}",
                    'to': f"room_{target_room + 1}",
                    'type': 'secret_door',
                    'description': 'Hidden connection',
                    'hidden': True
                })
                
        return connections
        
    def _create_loop_layout(self, rooms: List[Dict], room_count: int) -> List[Dict]:
        """Create a circular loop layout."""
        connections = []
        
        for i in range(1, room_count - 1):
            purpose = self._select_room_purpose(i, room_count)
            rooms.append({
                'id': i,
                'purpose': purpose,
                'loop_position': i
            })
            
            connections.append({
                'from': f"room_{i}",
                'to': f"room_{i + 1}",
                'type': 'corridor',
                'description': 'Curved passage'
            })
            
        # Close the loop by connecting last room back toward the beginning
        if len(rooms) > 3:
            connections.append({
                'from': f"room_{room_count - 1}",
                'to': 'room_2',
                'type': 'door',
                'description': 'Door completing the loop',
                'loop_closer': True
            })
            
        return connections
        
    def _select_room_purpose(self, room_index: int, total_rooms: int) -> str:
        """Select appropriate purpose for room based on position."""
        # Early rooms - guards and obstacles
        if room_index <= 2:
            return random.choice(['guardian', 'encounter', 'empty'])
        # Middle rooms - variety
        elif room_index < total_rooms - 2:
            return random.choice(['encounter', 'treasure', 'puzzle', 'trap', 'rest', 'empty'])
        # Late rooms - challenges before boss
        else:
            return random.choice(['encounter', 'treasure', 'guardian'])
            
    def _generate_fallback_room(self, room_spec: Dict, theme_data: Dict) -> Dict[str, Any]:
        """Generate basic room when room_generator is not available."""
        purposes = {
            'entrance': {'size': 'medium', 'description': 'Entry chamber'},
            'guardian': {'size': 'medium', 'description': 'Guard post'},
            'encounter': {'size': 'medium', 'description': 'Combat area'},
            'treasure': {'size': 'small', 'description': 'Treasure vault'},
            'boss': {'size': 'large', 'description': 'Final chamber'},
            'secret': {'size': 'small', 'description': 'Hidden room'}
        }
        
        purpose = room_spec.get('purpose', 'encounter')
        template = purposes.get(purpose, purposes['encounter'])
        
        return {
            'type': purpose,
            'size': template['size'],
            'description': template['description'],
            'features': [],
            'lighting': theme_data.get('lighting', 'dim'),
            'atmosphere': random.choice(theme_data.get('atmosphere', ['mysterious']))
        }
        
    def _apply_theme_to_room(self, base_room: Dict, theme_data: Dict, room_spec: Dict) -> Dict[str, Any]:
        """Apply thematic elements to a room."""
        themed_room = base_room.copy()
        
        # Add thematic features
        features = themed_room.get('features', [])
        env_features = theme_data.get('environmental_features', [])
        features.extend(random.sample(env_features, min(2, len(env_features))))
        
        # Add thematic atmosphere
        atmosphere = theme_data.get('atmosphere', [])
        if atmosphere:
            themed_room['atmosphere'] = random.choice(atmosphere)
            
        # Add thematic sounds
        sounds = theme_data.get('sounds', [])
        if sounds:
            themed_room['sounds'] = random.choice(sounds)
            
        # Set lighting based on theme
        themed_room['lighting'] = theme_data.get('lighting', 'dim')
        
        themed_room['features'] = features
        themed_room['theme'] = theme_data['name']
        
        return themed_room
        
    def place_treasures(self, dungeon: Dict, treasure_level: str = 'medium') -> Dict[str, Any]:
        """Distribute treasure throughout dungeon."""
        # Implementation would add treasure to appropriate rooms
        # For now, mark treasure locations
        for room in dungeon.get('rooms', []):
            if room.get('purpose') == 'treasure':
                room['has_treasure'] = True
                room['treasure_level'] = treasure_level
                
        return dungeon
        
    def populate_encounters(self, dungeon: Dict, difficulty: str = 'balanced', 
                          party_level: int = 1) -> Dict[str, Any]:
        """Place encounters with escalating difficulty."""
        theme_data = dungeon.get('theme_data', {})
        typical_enemies = theme_data.get('typical_enemies', ['goblin'])
        
        for room in dungeon.get('rooms', []):
            if room.get('purpose') in ['encounter', 'guardian', 'boss']:
                if room.get('purpose') == 'boss':
                    room['encounter'] = {
                        'type': 'boss',
                        'enemies': [random.choice(theme_data.get('boss_types', ['dragon']))],
                        'difficulty': 'hard'
                    }
                else:
                    room['encounter'] = {
                        'type': 'combat',
                        'enemies': random.sample(typical_enemies, random.randint(1, 3)),
                        'difficulty': difficulty
                    }
                    
        return dungeon
        
    def generate_boss(self, theme: str = 'generic', level: int = 5) -> Dict[str, Any]:
        """Create climactic boss encounter."""
        if theme in self.themes:
            boss_types = self.themes[theme].get('boss_types', ['generic_boss'])
            boss_type = random.choice(boss_types)
        else:
            boss_type = 'generic_boss'
            
        return {
            'type': 'boss_encounter',
            'boss_type': boss_type,
            'level': level,
            'theme': theme,
            'description': f"A powerful {boss_type} guards the final chamber",
            'special_abilities': ['legendary_actions', 'lair_actions'],
            'treasure': 'major'
        }
        
    def _identify_boss_room(self, rooms: List[Dict]) -> Optional[str]:
        """Find the boss room in the dungeon."""
        for room in rooms:
            if room.get('purpose') == 'boss':
                return room['id']
        return None
        
    def _identify_treasure_rooms(self, rooms: List[Dict]) -> List[str]:
        """Find all treasure rooms."""
        return [room['id'] for room in rooms if room.get('purpose') == 'treasure']
        
    def _identify_secret_rooms(self, rooms: List[Dict]) -> List[str]:
        """Find all secret rooms."""
        return [room['id'] for room in rooms if room.get('purpose') == 'secret']
        
    def get_help(self) -> str:
        """Return detailed help for the dungeon architect.
        
        Returns:
            Help text
        """
        help_text = super().get_help()
        help_text += "\nUsage Examples:\n"
        help_text += "  create_dungeon theme=crypt rooms=12 party_level=3\n"
        help_text += "  design_layout type=branching complexity=medium\n"
        help_text += "  generate_boss theme=necromancer level=5\n"
        help_text += "  place_treasures treasures=rich\n"
        help_text += "  populate_encounters encounters=balanced party_level=4\n"
        
        return help_text