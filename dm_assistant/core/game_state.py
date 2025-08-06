"""Game state management for the DM Assistant."""

import json
from typing import Any, Dict, Optional
from pathlib import Path
from .logic_engine import LogicEngine


class GameState:
    """Manages current game session state."""

    def __init__(self, logic_engine: Optional[LogicEngine] = None):
        """Initialize game state.
        
        Args:
            logic_engine: Optional LogicEngine instance
        """
        self.logic_engine = logic_engine or LogicEngine()
        self._state = {
            'session_id': None,
            'current_location': None,
            'players': {},
            'world': {},
            'inventory': {},
            'npcs': {},
            'encounters': {},
            'time': {
                'day': 1,
                'hour': 8,
                'minute': 0
            },
            'weather': 'clear',
            'custom': {}
        }
        
    def update_state(self, updates: Dict[str, Any]) -> None:
        """Update game state and sync with logic engine.
        
        Args:
            updates: Dictionary of state updates
        """
        def deep_update(base_dict: Dict, update_dict: Dict) -> None:
            """Recursively update nested dictionaries."""
            for key, value in update_dict.items():
                if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                    deep_update(base_dict[key], value)
                else:
                    base_dict[key] = value
                    
        deep_update(self._state, updates)
        self._sync_to_logic_engine()
        
    def get_state(self, key: Optional[str] = None) -> Any:
        """Get current state or specific state value.
        
        Args:
            key: Optional specific key to retrieve
            
        Returns:
            State value or entire state dict
        """
        if key is None:
            return self._state.copy()
        
        # Support nested key access with dot notation
        if '.' in key:
            keys = key.split('.')
            value = self._state
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return None
            return value
        else:
            return self._state.get(key)
            
    def set_player(self, player_id: str, player_data: Dict[str, Any]) -> None:
        """Set or update player data.
        
        Args:
            player_id: Unique player identifier
            player_data: Player information
        """
        if 'players' not in self._state:
            self._state['players'] = {}
        self._state['players'][player_id] = player_data
        self._sync_to_logic_engine()
        
    def get_player(self, player_id: str) -> Optional[Dict[str, Any]]:
        """Get player data by ID.
        
        Args:
            player_id: Player identifier
            
        Returns:
            Player data or None if not found
        """
        return self._state.get('players', {}).get(player_id)
        
    def set_location(self, location: str) -> None:
        """Set current location.
        
        Args:
            location: Location identifier
        """
        self._state['current_location'] = location
        self.logic_engine.add_fact('current_location', location)
        
    def add_to_inventory(self, item: str, quantity: int = 1) -> None:
        """Add item to inventory.
        
        Args:
            item: Item name
            quantity: Quantity to add
        """
        if 'inventory' not in self._state:
            self._state['inventory'] = {}
            
        current = self._state['inventory'].get(item, 0)
        self._state['inventory'][item] = current + quantity
        self.logic_engine.add_fact('has_item', item, self._state['inventory'][item])
        
    def remove_from_inventory(self, item: str, quantity: int = 1) -> bool:
        """Remove item from inventory.
        
        Args:
            item: Item name
            quantity: Quantity to remove
            
        Returns:
            True if successful, False if insufficient quantity
        """
        if 'inventory' not in self._state:
            return False
            
        current = self._state['inventory'].get(item, 0)
        if current < quantity:
            return False
            
        new_quantity = current - quantity
        if new_quantity <= 0:
            del self._state['inventory'][item]
        else:
            self._state['inventory'][item] = new_quantity
            
        self.logic_engine.add_fact('has_item', item, new_quantity)
        return True
        
    def advance_time(self, minutes: int = 0, hours: int = 0, days: int = 0) -> None:
        """Advance game time.
        
        Args:
            minutes: Minutes to advance
            hours: Hours to advance  
            days: Days to advance
        """
        time_state = self._state['time']
        
        # Add all time
        total_minutes = time_state['minute'] + minutes
        total_hours = time_state['hour'] + hours + (total_minutes // 60)
        total_days = time_state['day'] + days + (total_hours // 24)
        
        # Normalize
        time_state['minute'] = total_minutes % 60
        time_state['hour'] = total_hours % 24
        time_state['day'] = total_days
        
        self.logic_engine.add_fact('game_time', time_state['day'], time_state['hour'], time_state['minute'])
        
    def save_state(self, filename: str) -> None:
        """Save current state to file.
        
        Args:
            filename: File path to save to
        """
        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        save_data = {
            'state': self._state,
            'facts': self.logic_engine.get_all_facts()
        }
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2, ensure_ascii=False)
            
    def load_state(self, filename: str) -> None:
        """Load state from file.
        
        Args:
            filename: File path to load from
        """
        path = Path(filename)
        if not path.exists():
            raise FileNotFoundError(f"State file not found: {filename}")
            
        with open(path, 'r', encoding='utf-8') as f:
            save_data = json.load(f)
            
        self._state = save_data.get('state', {})
        
        # Restore facts to logic engine
        self.logic_engine.clear()
        facts = save_data.get('facts', [])
        for fact in facts:
            # Parse and re-add fact
            if '(' in fact:
                predicate = fact.split('(')[0]
                args_str = fact[fact.find('(')+1:fact.rfind(')')]
                if args_str:
                    # Simple parsing - handle quoted strings and numbers
                    args = []
                    for arg in args_str.split(', '):
                        arg = arg.strip()
                        if arg.startswith("'") and arg.endswith("'"):
                            args.append(arg[1:-1])  # Remove quotes
                        elif arg.isdigit():
                            args.append(int(arg))
                        else:
                            try:
                                args.append(float(arg))
                            except ValueError:
                                args.append(arg)
                    self.logic_engine.add_fact(predicate, *args)
                else:
                    self.logic_engine.add_fact(predicate)
                    
    def _sync_to_logic_engine(self) -> None:
        """Sync current state to logic engine facts."""
        # Add key state facts
        if self._state.get('current_location'):
            self.logic_engine.add_fact('current_location', self._state['current_location'])
            
        # Add inventory facts
        for item, quantity in self._state.get('inventory', {}).items():
            self.logic_engine.add_fact('has_item', item, quantity)
            
        # Add time facts
        time_state = self._state['time']
        self.logic_engine.add_fact('game_time', time_state['day'], time_state['hour'], time_state['minute'])
        
        # Add player facts
        for player_id, player_data in self._state.get('players', {}).items():
            self.logic_engine.add_fact('player', player_id)
            for key, value in player_data.items():
                self.logic_engine.add_fact('player_stat', player_id, key, value)
                
    def query_state(self, query: str) -> Any:
        """Query the game state using the logic engine.
        
        Args:
            query: Logic query string
            
        Returns:
            Query results
        """
        return self.logic_engine.query(query)