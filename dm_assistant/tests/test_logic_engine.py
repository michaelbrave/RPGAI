"""Tests for the LogicEngine class."""

import pytest
import tempfile
import json
from pathlib import Path

from dm_assistant.core.logic_engine import LogicEngine


class TestLogicEngine:
    """Test cases for LogicEngine."""

    def test_initialization(self):
        """Test that LogicEngine initializes properly."""
        engine = LogicEngine()
        assert engine is not None
        assert engine._predicates == set()
        assert engine._facts == []

    def test_add_fact(self):
        """Test adding facts to the knowledge base."""
        engine = LogicEngine()
        
        engine.add_fact('player', 'alice')
        engine.add_fact('player_stat', 'alice', 'strength', 15)
        
        assert 'player' in engine._predicates
        assert 'player_stat' in engine._predicates
        assert len(engine._facts) == 2

    def test_get_all_facts(self):
        """Test retrieving facts."""
        engine = LogicEngine()
        
        engine.add_fact('player', 'alice')
        engine.add_fact('player', 'bob')
        engine.add_fact('item', 'sword')
        
        all_facts = engine.get_all_facts()
        assert len(all_facts) == 3
        
        player_facts = engine.get_all_facts('player')
        assert len(player_facts) == 2

    def test_load_rules_from_json(self):
        """Test loading rules from JSON file."""
        engine = LogicEngine()
        
        # Create a temporary JSON rules file
        rules_data = {
            "predicates": ["test_predicate", "another_predicate"],
            "facts": [
                {"predicate": "test_predicate", "args": ["value1"]},
                {"predicate": "another_predicate", "args": ["value2", 42]}
            ],
            "rules": [
                {"rule": "derived_fact(X) <= test_predicate(X)"}
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(rules_data, f)
            temp_path = f.name
            
        try:
            engine.load_rules_from_json(temp_path)
            
            # Check predicates were loaded
            assert 'test_predicate' in engine._predicates
            assert 'another_predicate' in engine._predicates
            
            # Check facts were loaded
            facts = engine.get_all_facts()
            assert len(facts) >= 2
            
        finally:
            Path(temp_path).unlink()

    def test_load_rules_nonexistent_file(self):
        """Test loading rules from nonexistent file raises error."""
        engine = LogicEngine()
        
        with pytest.raises(FileNotFoundError):
            engine.load_rules_from_json('nonexistent_file.json')

    def test_clear(self):
        """Test clearing the knowledge base."""
        engine = LogicEngine()
        
        engine.add_fact('player', 'alice')
        engine.add_fact('item', 'sword')
        
        assert len(engine._facts) > 0
        assert len(engine._predicates) > 0
        
        engine.clear()
        
        assert len(engine._facts) == 0
        assert len(engine._predicates) == 0

    def test_get_predicates(self):
        """Test getting list of predicates."""
        engine = LogicEngine()
        
        engine.add_fact('player', 'alice')
        engine.add_fact('item', 'sword')
        
        predicates = engine.get_predicates()
        assert 'player' in predicates
        assert 'item' in predicates
        assert len(predicates) == 2

    def test_query_empty_result(self):
        """Test query that returns no results."""
        engine = LogicEngine()
        
        engine.add_fact('player', 'alice')
        result = engine.query("player('bob')")
        
        assert result == []

    def test_fact_with_different_types(self):
        """Test adding facts with different argument types."""
        engine = LogicEngine()
        
        # String arguments
        engine.add_fact('player_name', 'alice')
        
        # Integer arguments  
        engine.add_fact('player_level', 'alice', 5)
        
        # Mixed arguments
        engine.add_fact('player_stat', 'alice', 'strength', 15)
        
        facts = engine.get_all_facts()
        assert len(facts) == 3