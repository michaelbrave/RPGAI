"""Character creation tool plugin for the DM Assistant."""

import json
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from dm_assistant.tools.tool_manager import DMTool


class CharacterCreator(DMTool):
    """Generate complete D&D characters including stats, race, class, background, and equipment."""

    def __init__(self):
        """Initialize the character creator tool."""
        super().__init__()
        self.name = "character_creator"
        self.description = "Generate complete D&D characters with stats, race, class, and background"
        self.capabilities = ["generate_character", "generate_npc", "roll_stats", "assign_race", "assign_class"]
        
        # Load templates and configuration
        self.templates_path = Path(__file__).parent / 'templates'
        self.config = self._load_config()
        self.races = self._load_races()
        self.classes = self._load_classes()
        
        # Get dice roller for stat generation
        self.dice_roller = None
        
    def _load_config(self) -> Dict[str, Any]:
        """Load character generation configuration."""
        config_path = Path(__file__).parent / 'data.json'
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading character config: {e}")
                
        # Default configuration
        return {
            "stat_generation_methods": {
                "standard": {"name": "Standard (4d6 drop lowest)"},
                "point_buy": {"name": "Point Buy", "base_scores": [8,8,8,8,8,8]},
                "heroic": {"name": "Heroic (4d6 drop lowest, reroll 1s)"},
                "elite_array": {"name": "Elite Array", "scores": [15,14,13,12,10,8]}
            },
            "ability_scores": ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]
        }
        
    def _load_races(self) -> Dict[str, Any]:
        """Load race templates."""
        races_path = self.templates_path / 'races.json'
        if races_path.exists():
            try:
                with open(races_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('races', {})
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading races: {e}")
        return {}
        
    def _load_classes(self) -> Dict[str, Any]:
        """Load class templates."""
        classes_path = self.templates_path / 'classes.json'
        if classes_path.exists():
            try:
                with open(classes_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('classes', {})
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading classes: {e}")
        return {}
        
    def set_dice_roller(self, dice_roller):
        """Set the dice roller instance for stat generation."""
        self.dice_roller = dice_roller
        
    def execute(self, command: str, **kwargs) -> Any:
        """Execute a character creation command.
        
        Args:
            command: The command to execute
            **kwargs: Additional arguments
            
        Returns:
            Character creation result
        """
        if command == "generate_character":
            level = kwargs.get('level', 1)
            race = kwargs.get('race', 'random')
            char_class = kwargs.get('class', 'random')
            method = kwargs.get('method', 'standard')
            return self.generate_character(level, race, char_class, method)
            
        elif command == "generate_npc":
            role = kwargs.get('role', 'generic')
            level = kwargs.get('level', 1)
            return self.generate_npc(role, level)
            
        elif command == "roll_stats":
            method = kwargs.get('method', 'standard')
            return self.roll_ability_scores(method)
            
        elif command == "assign_race":
            race_name = kwargs.get('race', 'random')
            stats = kwargs.get('stats', {})
            return self.assign_race(race_name, stats)
            
        elif command == "assign_class":
            class_name = kwargs.get('class', 'random')
            level = kwargs.get('level', 1)
            stats = kwargs.get('stats', {})
            return self.assign_class(class_name, level, stats)
            
        else:
            raise ValueError(f"Unknown command: {command}")
            
    def generate_character(self, level: int = 1, race: str = 'random', 
                          char_class: str = 'random', method: str = 'standard') -> Dict[str, Any]:
        """Generate a complete random character.
        
        Args:
            level: Character level (1-5)
            race: Race name or 'random'
            char_class: Class name or 'random'  
            method: Stat generation method
            
        Returns:
            Complete character data
        """
        try:
            # Generate ability scores
            stats_result = self.roll_ability_scores(method)
            if 'error' in stats_result:
                return stats_result
                
            base_stats = stats_result['scores']
            
            # Assign race
            race_result = self.assign_race(race, base_stats)
            if 'error' in race_result:
                return race_result
                
            # Assign class
            class_result = self.assign_class(char_class, level, race_result['final_stats'])
            if 'error' in class_result:
                return class_result
                
            # Combine all character data
            character = {
                'name': self._generate_name(),
                'level': level,
                'race': race_result['race'],
                'class': class_result['class'],
                'stats': {
                    'base_scores': base_stats,
                    'racial_modifiers': race_result['modifiers'],
                    'final_scores': race_result['final_stats']
                },
                'hit_points': self._calculate_hit_points(class_result['class']['hit_die'], 
                                                       race_result['final_stats']['constitution'], level),
                'armor_class': 10 + self._ability_modifier(race_result['final_stats']['dexterity']),
                'proficiency_bonus': self._proficiency_bonus(level),
                'features': class_result['features'],
                'traits': race_result['traits'],
                'languages': race_result['languages'],
                'generated_by': 'character_creator'
            }
            
            return character
            
        except Exception as e:
            return {'error': f"Character generation failed: {str(e)}"}
            
    def generate_npc(self, role: str = 'generic', level: int = 1) -> Dict[str, Any]:
        """Generate an NPC with specific role.
        
        Args:
            role: NPC role (merchant, guard, scholar, etc.)
            level: NPC level
            
        Returns:
            NPC character data
        """
        npc_config = self.config.get('npc_roles', {}).get(role, {})
        
        # Choose appropriate class for role
        preferred_classes = npc_config.get('preferred_classes', list(self.classes.keys()))
        char_class = random.choice(preferred_classes)
        
        # Adjust level based on role
        level_range = npc_config.get('level_range', [1, level])
        actual_level = random.randint(level_range[0], min(level_range[1], level))
        
        # Generate with role-appropriate adjustments
        character = self.generate_character(actual_level, 'random', char_class)
        
        if 'error' not in character:
            character['role'] = role
            character['npc'] = True
            
        return character
        
    def roll_ability_scores(self, method: str = 'standard') -> Dict[str, Any]:
        """Generate ability scores using various methods.
        
        Args:
            method: Method to use ('standard', 'point_buy', 'heroic', 'elite_array')
            
        Returns:
            Ability scores result
        """
        if method == 'elite_array':
            scores = self.config['stat_generation_methods']['elite_array']['scores'].copy()
            random.shuffle(scores)  # Randomize assignment
            return self._format_ability_scores(scores, method)
            
        elif method == 'point_buy':
            # For now, generate a reasonable point-buy equivalent
            base_scores = [13, 13, 13, 12, 12, 10]
            random.shuffle(base_scores)
            return self._format_ability_scores(base_scores, method)
            
        elif method in ['standard', 'heroic']:
            scores = []
            for _ in range(6):
                if self.dice_roller:
                    if method == 'standard':
                        roll_result = self.dice_roller.execute('custom', count=4, sides=6)
                        rolls = roll_result['rolls']
                        rolls.sort()
                        score = sum(rolls[1:])  # Drop lowest
                    else:  # heroic
                        roll_result = self.dice_roller.execute('custom', count=4, sides=6)
                        rolls = [max(1, roll) if roll == 1 else roll for roll in roll_result['rolls']]  # Reroll 1s
                        rolls.sort()
                        score = sum(rolls[1:])
                else:
                    # Fallback without dice roller
                    if method == 'standard':
                        rolls = [random.randint(1, 6) for _ in range(4)]
                        rolls.sort()
                        score = sum(rolls[1:])
                    else:  # heroic
                        rolls = []
                        for _ in range(4):
                            roll = random.randint(1, 6)
                            if roll == 1:
                                roll = random.randint(1, 6)  # Reroll 1s
                            rolls.append(roll)
                        rolls.sort()
                        score = sum(rolls[1:])
                        
                scores.append(score)
                
            return self._format_ability_scores(scores, method)
            
        else:
            return {'error': f"Unknown stat generation method: {method}"}
            
    def _format_ability_scores(self, scores: List[int], method: str) -> Dict[str, Any]:
        """Format ability scores into a standardized result."""
        ability_names = self.config['ability_scores']
        
        # Create dict mapping ability names to scores
        ability_dict = {}
        for i, ability in enumerate(ability_names):
            ability_dict[ability] = scores[i] if i < len(scores) else 10
            
        return {
            'method': method,
            'scores': ability_dict,
            'score_list': scores,
            'total': sum(scores),
            'details': f"Generated using {method}: {scores}"
        }
        
    def assign_race(self, race_name: str = 'random', base_stats: Dict[str, int] = None) -> Dict[str, Any]:
        """Apply racial bonuses and features.
        
        Args:
            race_name: Race name or 'random'
            base_stats: Base ability scores
            
        Returns:
            Race assignment result
        """
        if base_stats is None:
            base_stats = {ability: 10 for ability in self.config['ability_scores']}
            
        # Select race
        if race_name == 'random' or race_name not in self.races:
            race_name = random.choice(list(self.races.keys()))
            
        race_data = self.races[race_name].copy()
        
        # Apply racial ability modifiers
        modifiers = race_data.get('ability_modifiers', {})
        final_stats = base_stats.copy()
        
        for ability, modifier in modifiers.items():
            if ability in final_stats:
                final_stats[ability] += modifier
                
        return {
            'race': race_data,
            'race_name': race_name,
            'modifiers': modifiers,
            'final_stats': final_stats,
            'traits': race_data.get('traits', []),
            'languages': race_data.get('languages', []),
            'size': race_data.get('size', 'Medium'),
            'speed': race_data.get('speed', 30)
        }
        
    def assign_class(self, class_name: str = 'random', level: int = 1, 
                    stats: Dict[str, int] = None) -> Dict[str, Any]:
        """Apply class features and proficiencies.
        
        Args:
            class_name: Class name or 'random'
            level: Character level
            stats: Current ability scores
            
        Returns:
            Class assignment result
        """
        if stats is None:
            stats = {ability: 10 for ability in self.config['ability_scores']}
            
        # Select class
        if class_name == 'random' or class_name not in self.classes:
            class_name = random.choice(list(self.classes.keys()))
            
        class_data = self.classes[class_name].copy()
        
        # Get features for this level
        features = {}
        for lvl in range(1, level + 1):
            lvl_features = class_data.get('features', {}).get(str(lvl), [])
            features[lvl] = lvl_features
            
        return {
            'class': class_data,
            'class_name': class_name,
            'level': level,
            'features': features,
            'hit_die': class_data.get('hit_die', 6),
            'proficiencies': {
                'armor': class_data.get('armor_proficiencies', []),
                'weapons': class_data.get('weapon_proficiencies', []),
                'saving_throws': class_data.get('saving_throw_proficiencies', []),
                'skills': class_data.get('skill_list', [])
            }
        }
        
    def _generate_name(self) -> str:
        """Generate a random character name."""
        first_names = ["Aerdrie", "Ahvir", "Aramil", "Aranea", "Berris", "Cithal", "Dayereth", "Enna", "Galinndan", "Hadarai", "Immeral", "Ivellios", "Korfel", "Lamlis", "Laucian", "Mindartis", "Naal", "Nutae", "Paelynn", "Peren", "Quarion", "Riardon", "Rolen", "Silvyr", "Suhnab", "Thamior", "Theriatis", "Thervan", "Uthemar", "Vanuath", "Varis"]
        return random.choice(first_names)
        
    def _ability_modifier(self, score: int) -> int:
        """Calculate ability modifier from score."""
        return (score - 10) // 2
        
    def _proficiency_bonus(self, level: int) -> int:
        """Calculate proficiency bonus for level."""
        return 2 + ((level - 1) // 4)
        
    def _calculate_hit_points(self, hit_die: int, constitution_score: int, level: int) -> int:
        """Calculate hit points for character."""
        con_modifier = self._ability_modifier(constitution_score)
        
        # First level gets max hit die + con modifier
        hp = hit_die + con_modifier
        
        # Additional levels get average + con modifier
        for _ in range(level - 1):
            hp += (hit_die // 2 + 1) + con_modifier
            
        return max(1, hp)  # Minimum 1 HP
        
    def get_help(self) -> str:
        """Return detailed help for the character creator.
        
        Returns:
            Help text
        """
        help_text = super().get_help()
        help_text += "\nUsage Examples:\n"
        help_text += "  generate_character level=3 race=elf class=wizard\n"
        help_text += "  generate_npc role=merchant level=2\n"
        help_text += "  roll_stats method=point_buy\n"
        help_text += "  assign_race race=dwarf\n"
        help_text += "  assign_class class=fighter level=5\n"
        
        return help_text