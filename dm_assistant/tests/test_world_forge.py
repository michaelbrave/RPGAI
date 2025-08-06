"""Tests for the WorldForge class."""

import pytest
import tempfile
import json
from pathlib import Path

from dm_assistant.core.world_forge import WorldForge


class TestWorldForge:
    """Test cases for WorldForge."""

    def setup_method(self):
        """Set up test fixtures."""
        # Create a temporary directory with test templates
        self.temp_dir = tempfile.mkdtemp()
        self.templates_path = Path(self.temp_dir)
        
        # Create a simple test template
        test_template = {
            "simple_room": {
                "size": ["small", "medium", "large"],
                "type": "chamber",
                "features": {
                    "type": "random_choice",
                    "options": ["altar", "statue", "pool"]
                }
            },
            "complex_room": {
                "size": {
                    "type": "random_choice",
                    "options": ["small", "medium", "large"],
                    "weights": [0.5, 0.3, 0.2]
                },
                "treasure": {
                    "type": "dice_roll",
                    "count": 1,
                    "sides": 6,
                    "modifier": 2
                }
            }
        }
        
        with open(self.templates_path / 'test_template.json', 'w') as f:
            json.dump(test_template, f)

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        """Test WorldForge initialization."""
        forge = WorldForge(str(self.templates_path))
        
        assert forge.templates_path == self.templates_path
        assert 'test_template' in forge.templates

    def test_initialization_nonexistent_path(self):
        """Test initialization with nonexistent path."""
        forge = WorldForge('/nonexistent/path')
        
        assert forge.templates == {}

    def test_get_template_ids(self):
        """Test getting list of template IDs."""
        forge = WorldForge(str(self.templates_path))
        
        template_ids = forge.get_template_ids()
        assert 'test_template' in template_ids

    def test_generate_content_simple(self):
        """Test generating content from simple template."""
        forge = WorldForge(str(self.templates_path))
        
        result = forge.generate_content('test_template.simple_room')
        
        assert 'size' in result
        assert result['size'] in ['small', 'medium', 'large']
        assert result['type'] == 'chamber'
        assert 'features' in result

    def test_generate_content_with_constraints(self):
        """Test generating content with constraints."""
        forge = WorldForge(str(self.templates_path))
        
        result = forge.generate_content('test_template.simple_room', size='large')
        
        assert result['size'] == 'large'
        assert result['type'] == 'chamber'

    def test_generate_content_nonexistent_template(self):
        """Test generating content from nonexistent template."""
        forge = WorldForge(str(self.templates_path))
        
        with pytest.raises(ValueError, match="Template not found"):
            forge.generate_content('nonexistent_template')

    def test_weighted_choice(self):
        """Test weighted random choice."""
        forge = WorldForge(str(self.templates_path))
        
        options = ['a', 'b', 'c']
        weights = [1.0, 0.0, 0.0]  # Should always choose 'a'
        
        # Run multiple times to ensure consistency
        results = [forge._weighted_choice(options, weights) for _ in range(10)]
        assert all(result == 'a' for result in results)

    def test_weighted_choice_no_weights(self):
        """Test weighted choice without weights (uniform distribution)."""
        forge = WorldForge(str(self.templates_path))
        
        options = ['a', 'b', 'c']
        
        # Should return one of the options
        result = forge._weighted_choice(options)
        assert result in options

    def test_handle_special_type_random_int(self):
        """Test random integer generation."""
        forge = WorldForge(str(self.templates_path))
        
        config = {
            "type": "random_int",
            "min": 5,
            "max": 10
        }
        
        result = forge._handle_special_type(config, {})
        assert isinstance(result, int)
        assert 5 <= result <= 10

    def test_handle_special_type_dice_roll(self):
        """Test dice roll generation."""
        forge = WorldForge(str(self.templates_path))
        
        config = {
            "type": "dice_roll",
            "count": 1,
            "sides": 6,
            "modifier": 2
        }
        
        result = forge._handle_special_type(config, {})
        assert isinstance(result, int)
        assert 3 <= result <= 8  # 1d6+2 range

    def test_handle_special_type_list_of(self):
        """Test list generation."""
        forge = WorldForge(str(self.templates_path))
        
        config = {
            "type": "list_of",
            "count": 3,
            "item": "test_item"
        }
        
        result = forge._handle_special_type(config, {})
        assert isinstance(result, list)
        assert len(result) == 3
        assert all(item == "test_item" for item in result)

    def test_handle_special_type_conditional(self):
        """Test conditional generation."""
        forge = WorldForge(str(self.templates_path))
        
        config = {
            "type": "conditional",
            "condition": {"size": "large"},
            "if_true": "big_treasure",
            "if_false": "small_treasure"
        }
        
        # Test with condition met
        result = forge._handle_special_type(config, {"size": "large"})
        assert result == "big_treasure"
        
        # Test with condition not met
        result = forge._handle_special_type(config, {"size": "small"})
        assert result == "small_treasure"

    def test_check_condition(self):
        """Test condition checking."""
        forge = WorldForge(str(self.templates_path))
        
        condition = {"size": "large", "type": "chamber"}
        constraints = {"size": "large", "type": "chamber", "extra": "value"}
        
        assert forge._check_condition(condition, constraints) is True
        
        # Test with missing constraint
        constraints_missing = {"size": "large"}
        assert forge._check_condition(condition, constraints_missing) is False
        
        # Test with wrong value
        constraints_wrong = {"size": "small", "type": "chamber"}
        assert forge._check_condition(condition, constraints_wrong) is False

    def test_reload_templates(self):
        """Test reloading templates."""
        forge = WorldForge(str(self.templates_path))
        
        initial_count = len(forge.templates)
        
        # Add another template file
        new_template = {"new_room": {"size": "huge"}}
        with open(self.templates_path / 'new_template.json', 'w') as f:
            json.dump(new_template, f)
        
        forge.reload_templates()
        
        assert len(forge.templates) == initial_count + 1
        assert 'new_template' in forge.templates

    def test_validate_generation(self):
        """Test generation validation."""
        from dm_assistant.core.logic_engine import LogicEngine
        
        forge = WorldForge(str(self.templates_path))
        logic_engine = LogicEngine()
        
        generated_content = {
            "size": "large",
            "type": "chamber"
        }
        
        # Should return True when no specific validation rules exist
        result = forge.validate_generation(generated_content, logic_engine)
        assert result is True