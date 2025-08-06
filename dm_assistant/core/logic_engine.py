"""Logic engine using pyDatalog with JSON rule loading capability."""

import json
from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path

try:
    from pyDatalog import pyDatalog
except ImportError:
    pyDatalog = None


class LogicEngine:
    """Wrapper for pyDatalog with JSON rule loading capability."""

    def __init__(self):
        """Initialize the logic engine."""
        if pyDatalog is None:
            raise ImportError("pyDatalog is required but not installed")
        
        pyDatalog.clear()
        self._predicates = set()
        self._facts = []
        
    def load_rules_from_json(self, json_file_path: str) -> None:
        """Load rules from JSON format into pyDatalog.
        
        Args:
            json_file_path: Path to the JSON rules file
        """
        path = Path(json_file_path)
        if not path.exists():
            raise FileNotFoundError(f"Rules file not found: {json_file_path}")
            
        with open(path, 'r', encoding='utf-8') as f:
            rules_data = json.load(f)
            
        # Load predicates
        if 'predicates' in rules_data:
            for predicate in rules_data['predicates']:
                self._predicates.add(predicate)
                pyDatalog.create_terms(predicate)
                
        # Load facts
        if 'facts' in rules_data:
            for fact_data in rules_data['facts']:
                predicate = fact_data['predicate']
                args = fact_data.get('args', [])
                self.add_fact(predicate, *args)
                
        # Load rules
        if 'rules' in rules_data:
            for rule_data in rules_data['rules']:
                rule_str = rule_data['rule']
                pyDatalog.load(rule_str)
                
    def add_fact(self, predicate: str, *args) -> None:
        """Add a fact to the knowledge base.
        
        Args:
            predicate: The predicate name
            *args: Arguments for the fact
        """
        if predicate not in self._predicates:
            self._predicates.add(predicate)
            pyDatalog.create_terms(predicate)
            
        # Convert arguments to appropriate types
        converted_args = []
        for arg in args:
            if isinstance(arg, str):
                # String literals should be quoted
                converted_args.append(f"'{arg}'")
            else:
                converted_args.append(str(arg))
                
        fact_str = f"{predicate}({', '.join(converted_args)})"
        self._facts.append(fact_str)
        pyDatalog.load(f"+{fact_str}")
        
    def query(self, query_string: str) -> List[Tuple]:
        """Execute a query and return results.
        
        Args:
            query_string: The query to execute
            
        Returns:
            List of tuples containing query results
        """
        try:
            # Create a variable for the query if needed
            if '(' in query_string:
                predicate = query_string.split('(')[0]
                if predicate not in self._predicates:
                    pyDatalog.create_terms(predicate)
                    
            # Execute the query
            result = pyDatalog.ask(query_string)
            
            if result is None:
                return []
                
            # Convert result to list of tuples
            if hasattr(result, 'data'):
                return [tuple(row) for row in result.data]
            else:
                return [result] if result else []
                
        except Exception as e:
            print(f"Query error: {e}")
            return []
            
    def get_all_facts(self, predicate: str = None) -> List[str]:
        """Retrieve facts, optionally filtered by predicate.
        
        Args:
            predicate: Optional predicate to filter by
            
        Returns:
            List of fact strings
        """
        if predicate is None:
            return self._facts.copy()
        else:
            return [fact for fact in self._facts if fact.startswith(predicate)]
            
    def clear(self) -> None:
        """Clear all facts and rules from the knowledge base."""
        pyDatalog.clear()
        self._predicates.clear()
        self._facts.clear()
        
    def get_predicates(self) -> List[str]:
        """Get list of all registered predicates.
        
        Returns:
            List of predicate names
        """
        return list(self._predicates)