"""Dice rolling tool plugin for the DM Assistant."""

import json
import random
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from dm_assistant.tools.tool_manager import DMTool


class DiceRoller(DMTool):
    """Dice rolling tool with various dice types and modifiers."""

    def __init__(self):
        """Initialize the dice roller tool."""
        super().__init__()
        self.name = "dice_roller"
        self.description = "Roll dice with various notations and modifiers"
        self.capabilities = ["roll", "advantage", "disadvantage", "custom", "stats"]
        
        # Load dice configurations
        self.config = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load dice configurations from data.json.
        
        Returns:
            Configuration dictionary
        """
        config_path = Path(__file__).parent / 'data.json'
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading dice config: {e}")
                
        # Default configuration if file doesn't exist
        return {
            "standard_dice": [4, 6, 8, 10, 12, 20, 100],
            "ability_scores": {
                "method": "4d6_drop_lowest",
                "count": 6
            },
            "common_rolls": {
                "attack": "1d20",
                "damage": "1d8",
                "initiative": "1d20"
            }
        }
        
    def execute(self, command: str, **kwargs) -> Any:
        """Execute a dice rolling command.
        
        Args:
            command: The command to execute
            **kwargs: Additional arguments
            
        Returns:
            Roll result
        """
        if command == "roll":
            dice_notation = kwargs.get('dice', '1d20')
            return self.roll_dice_notation(dice_notation)
            
        elif command == "advantage":
            dice_notation = kwargs.get('dice', '1d20')
            return self.roll_advantage(dice_notation)
            
        elif command == "disadvantage":
            dice_notation = kwargs.get('dice', '1d20')
            return self.roll_disadvantage(dice_notation)
            
        elif command == "custom":
            return self.roll_custom(**kwargs)
            
        elif command == "stats":
            method = kwargs.get('method', 'standard')
            return self.roll_ability_scores(method)
            
        else:
            raise ValueError(f"Unknown command: {command}")
            
    def roll_dice_notation(self, dice_string: str) -> Dict[str, Any]:
        """Roll dice using standard notation (e.g., '3d6+2').
        
        Args:
            dice_string: Dice notation string
            
        Returns:
            Roll result dictionary
        """
        try:
            num_dice, die_type, modifier = self.parse_dice_notation(dice_string)
            rolls = self.roll_dice(num_dice, die_type)
            total = sum(rolls) + modifier
            
            return {
                'notation': dice_string,
                'rolls': rolls,
                'modifier': modifier,
                'total': total,
                'details': f"{rolls} + {modifier} = {total}" if modifier != 0 else f"{rolls} = {total}"
            }
        except ValueError as e:
            return {'error': str(e)}
            
    def roll_advantage(self, dice_string: str) -> Dict[str, Any]:
        """Roll with advantage (roll twice, take higher).
        
        Args:
            dice_string: Dice notation string
            
        Returns:
            Advantage roll result
        """
        try:
            num_dice, die_type, modifier = self.parse_dice_notation(dice_string)
            
            # Roll twice
            rolls1 = self.roll_dice(num_dice, die_type)
            rolls2 = self.roll_dice(num_dice, die_type)
            
            total1 = sum(rolls1) + modifier
            total2 = sum(rolls2) + modifier
            
            # Take the higher result
            if total1 >= total2:
                chosen_rolls, chosen_total = rolls1, total1
                discarded_rolls, discarded_total = rolls2, total2
            else:
                chosen_rolls, chosen_total = rolls2, total2
                discarded_rolls, discarded_total = rolls1, total1
                
            return {
                'notation': dice_string,
                'type': 'advantage',
                'rolls': [rolls1, rolls2],
                'totals': [total1, total2],
                'chosen_rolls': chosen_rolls,
                'chosen_total': chosen_total,
                'discarded_rolls': discarded_rolls,
                'discarded_total': discarded_total,
                'modifier': modifier,
                'details': f"Advantage: [{total1}, {total2}] -> {chosen_total}"
            }
        except ValueError as e:
            return {'error': str(e)}
            
    def roll_disadvantage(self, dice_string: str) -> Dict[str, Any]:
        """Roll with disadvantage (roll twice, take lower).
        
        Args:
            dice_string: Dice notation string
            
        Returns:
            Disadvantage roll result
        """
        try:
            num_dice, die_type, modifier = self.parse_dice_notation(dice_string)
            
            # Roll twice
            rolls1 = self.roll_dice(num_dice, die_type)
            rolls2 = self.roll_dice(num_dice, die_type)
            
            total1 = sum(rolls1) + modifier
            total2 = sum(rolls2) + modifier
            
            # Take the lower result
            if total1 <= total2:
                chosen_rolls, chosen_total = rolls1, total1
                discarded_rolls, discarded_total = rolls2, total2
            else:
                chosen_rolls, chosen_total = rolls2, total2
                discarded_rolls, discarded_total = rolls1, total1
                
            return {
                'notation': dice_string,
                'type': 'disadvantage',
                'rolls': [rolls1, rolls2],
                'totals': [total1, total2],
                'chosen_rolls': chosen_rolls,
                'chosen_total': chosen_total,
                'discarded_rolls': discarded_rolls,
                'discarded_total': discarded_total,
                'modifier': modifier,
                'details': f"Disadvantage: [{total1}, {total2}] -> {chosen_total}"
            }
        except ValueError as e:
            return {'error': str(e)}
            
    def roll_custom(self, **kwargs) -> Dict[str, Any]:
        """Roll custom dice configuration.
        
        Args:
            **kwargs: Custom roll parameters
            
        Returns:
            Custom roll result
        """
        count = kwargs.get('count', 1)
        sides = kwargs.get('sides', 6)
        modifier = kwargs.get('modifier', 0)
        
        rolls = self.roll_dice(count, sides)
        total = sum(rolls) + modifier
        
        return {
            'type': 'custom',
            'count': count,
            'sides': sides,
            'modifier': modifier,
            'rolls': rolls,
            'total': total,
            'details': f"{count}d{sides}{'+' + str(modifier) if modifier > 0 else modifier if modifier < 0 else ''}: {rolls} = {total}"
        }
        
    def roll_ability_scores(self, method: str = 'standard') -> Dict[str, Any]:
        """Roll ability scores using various methods.
        
        Args:
            method: Method to use ('standard', 'heroic', 'classic')
            
        Returns:
            Ability scores result
        """
        methods = {
            'standard': lambda: self._roll_4d6_drop_lowest(),
            'heroic': lambda: self._roll_4d6_drop_lowest_reroll_ones(),
            'classic': lambda: self._roll_3d6(),
            'point_buy': lambda: [15, 14, 13, 12, 10, 8]  # Standard point buy array
        }
        
        if method not in methods:
            return {'error': f"Unknown ability score method: {method}"}
            
        if method == 'point_buy':
            scores = methods[method]()
            return {
                'method': method,
                'scores': scores,
                'details': f"Point buy array: {scores}"
            }
        else:
            scores = []
            all_rolls = []
            
            for i in range(6):
                result = methods[method]()
                if isinstance(result, dict):
                    scores.append(result['total'])
                    all_rolls.append(result['rolls'])
                else:
                    scores.append(result)
                    all_rolls.append([result])
                    
            return {
                'method': method,
                'scores': scores,
                'all_rolls': all_rolls,
                'details': f"Rolled {method}: {scores} (total: {sum(scores)})"
            }
            
    def _roll_4d6_drop_lowest(self) -> Dict[str, Any]:
        """Roll 4d6 and drop the lowest die."""
        rolls = self.roll_dice(4, 6)
        rolls.sort()
        kept_rolls = rolls[1:]  # Drop the lowest (first after sorting)
        total = sum(kept_rolls)
        
        return {
            'rolls': rolls,
            'kept': kept_rolls,
            'dropped': rolls[0],
            'total': total
        }
        
    def _roll_4d6_drop_lowest_reroll_ones(self) -> Dict[str, Any]:
        """Roll 4d6, reroll 1s, drop lowest."""
        rolls = []
        for _ in range(4):
            roll = random.randint(1, 6)
            if roll == 1:
                roll = random.randint(1, 6)  # Reroll ones once
            rolls.append(roll)
            
        rolls.sort()
        kept_rolls = rolls[1:]
        total = sum(kept_rolls)
        
        return {
            'rolls': rolls,
            'kept': kept_rolls,
            'dropped': rolls[0],
            'total': total
        }
        
    def _roll_3d6(self) -> int:
        """Roll 3d6 straight."""
        return sum(self.roll_dice(3, 6))
        
    def parse_dice_notation(self, dice_string: str) -> Tuple[int, int, int]:
        """Parse dice notation like '3d6+2' into components.
        
        Args:
            dice_string: Dice notation string
            
        Returns:
            Tuple of (num_dice, die_type, modifier)
        """
        # Clean up the string
        dice_string = dice_string.strip().lower().replace(' ', '')
        
        # Handle common shortcuts
        if dice_string in self.config.get('common_rolls', {}):
            dice_string = self.config['common_rolls'][dice_string]
            
        # Parse the notation using regex
        pattern = r'^(\d*)d(\d+)([+-]\d+)?$'
        match = re.match(pattern, dice_string)
        
        if not match:
            raise ValueError(f"Invalid dice notation: {dice_string}")
            
        num_dice = int(match.group(1)) if match.group(1) else 1
        die_type = int(match.group(2))
        modifier = int(match.group(3)) if match.group(3) else 0
        
        # Validate
        if num_dice <= 0:
            raise ValueError("Number of dice must be positive")
        if die_type <= 0:
            raise ValueError("Die type must be positive")
        if num_dice > 100:
            raise ValueError("Too many dice (max 100)")
            
        return num_dice, die_type, modifier
        
    def roll_dice(self, num_dice: int, die_type: int) -> List[int]:
        """Perform the actual dice rolling.
        
        Args:
            num_dice: Number of dice to roll
            die_type: Type of die (number of sides)
            
        Returns:
            List of individual roll results
        """
        return [random.randint(1, die_type) for _ in range(num_dice)]
        
    def get_help(self) -> str:
        """Return detailed help for the dice roller.
        
        Returns:
            Help text
        """
        help_text = super().get_help()
        help_text += "\nUsage Examples:\n"
        help_text += "  roll 1d20+5     - Roll 1d20 with +5 modifier\n"
        help_text += "  roll 3d6        - Roll 3d6\n"
        help_text += "  advantage 1d20  - Roll with advantage\n"
        help_text += "  disadvantage 1d20 - Roll with disadvantage\n"
        help_text += "  stats standard  - Roll ability scores\n"
        help_text += "  custom count=2 sides=10 modifier=3 - Custom roll\n"
        
        return help_text