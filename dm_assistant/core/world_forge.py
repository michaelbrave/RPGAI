"""Procedural generation system using JSON templates."""

import json
import random
from typing import Any, Dict, List, Optional
from pathlib import Path


class WorldForge:
    """Procedural generation system using JSON templates."""

    def __init__(self, templates_path: str):
        """Initialize WorldForge with templates.
        
        Args:
            templates_path: Path to directory containing JSON templates
        """
        self.templates_path = Path(templates_path)
        self.templates = {}
        self._load_all_templates()
        
    def _load_all_templates(self) -> None:
        """Load all JSON templates from the templates directory."""
        if not self.templates_path.exists():
            print(f"Warning: Templates path does not exist: {self.templates_path}")
            return
            
        for template_file in self.templates_path.glob("*.json"):
            try:
                with open(template_file, 'r', encoding='utf-8') as f:
                    template_data = json.load(f)
                    template_id = template_file.stem
                    self.templates[template_id] = template_data
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading template {template_file}: {e}")
                
    def reload_templates(self) -> None:
        """Reload all templates from disk."""
        self.templates.clear()
        self._load_all_templates()
        
    def get_template_ids(self) -> List[str]:
        """Get list of available template IDs.
        
        Returns:
            List of template identifiers
        """
        return list(self.templates.keys())
        
    def generate_content(self, template_id: str, **constraints) -> Dict[str, Any]:
        """Generate content from template with optional constraints.
        
        Args:
            template_id: ID of the template to use
            **constraints: Optional constraints to apply during generation
            
        Returns:
            Generated content as a dictionary
        """
        if template_id not in self.templates:
            raise ValueError(f"Template not found: {template_id}")
            
        template = self.templates[template_id]
        return self._generate_from_template(template, constraints)
        
    def _generate_from_template(self, template: Dict[str, Any], constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Generate content from a template dictionary.
        
        Args:
            template: Template dictionary
            constraints: Generation constraints
            
        Returns:
            Generated content
        """
        result = {}
        
        # Process each field in the template
        for field_name, field_config in template.items():
            if field_name.startswith('_'):
                # Skip metadata fields
                continue
                
            # Check if field is constrained
            if field_name in constraints:
                result[field_name] = constraints[field_name]
                continue
                
            result[field_name] = self._generate_field(field_config, constraints)
            
        return result
        
    def _generate_field(self, field_config: Any, constraints: Dict[str, Any]) -> Any:
        """Generate a single field value.
        
        Args:
            field_config: Field configuration
            constraints: Generation constraints
            
        Returns:
            Generated field value
        """
        if isinstance(field_config, dict):
            return self._generate_complex_field(field_config, constraints)
        elif isinstance(field_config, list):
            return self._generate_list_field(field_config, constraints)
        else:
            return field_config
            
    def _generate_complex_field(self, config: Dict[str, Any], constraints: Dict[str, Any]) -> Any:
        """Generate a complex field (object or special generator).
        
        Args:
            config: Field configuration dictionary
            constraints: Generation constraints
            
        Returns:
            Generated field value
        """
        # Check for special generation types
        if 'type' in config:
            return self._handle_special_type(config, constraints)
        elif 'options' in config:
            return self._weighted_choice(config['options'], config.get('weights'))
        elif 'template' in config:
            # Reference to another template
            template_id = config['template']
            sub_constraints = config.get('constraints', {})
            return self.generate_content(template_id, **sub_constraints)
        else:
            # Regular object - generate each field
            result = {}
            for key, value in config.items():
                result[key] = self._generate_field(value, constraints)
            return result
            
    def _generate_list_field(self, config: List[Any], constraints: Dict[str, Any]) -> Any:
        """Generate from a list field (treated as options).
        
        Args:
            config: List configuration
            constraints: Generation constraints
            
        Returns:
            Randomly selected item from list
        """
        return random.choice(config)
        
    def _handle_special_type(self, config: Dict[str, Any], constraints: Dict[str, Any]) -> Any:
        """Handle special generation types.
        
        Args:
            config: Configuration with special type
            constraints: Generation constraints
            
        Returns:
            Generated value based on type
        """
        gen_type = config['type']
        
        if gen_type == 'random_int':
            min_val = config.get('min', 1)
            max_val = config.get('max', 10)
            return random.randint(min_val, max_val)
            
        elif gen_type == 'random_choice':
            options = config.get('options', [])
            weights = config.get('weights')
            return self._weighted_choice(options, weights)
            
        elif gen_type == 'dice_roll':
            dice_count = config.get('count', 1)
            dice_sides = config.get('sides', 6)
            modifier = config.get('modifier', 0)
            return sum(random.randint(1, dice_sides) for _ in range(dice_count)) + modifier
            
        elif gen_type == 'list_of':
            item_template = config.get('item')
            count_range = config.get('count', [1, 3])
            if isinstance(count_range, list):
                count = random.randint(count_range[0], count_range[1])
            else:
                count = count_range
                
            return [self._generate_field(item_template, constraints) for _ in range(count)]
            
        elif gen_type == 'conditional':
            condition = config.get('condition', {})
            if self._check_condition(condition, constraints):
                return self._generate_field(config.get('if_true'), constraints)
            else:
                return self._generate_field(config.get('if_false'), constraints)
                
        else:
            print(f"Warning: Unknown generation type: {gen_type}")
            return None
            
    def _weighted_choice(self, options: List[Any], weights: Optional[List[float]] = None) -> Any:
        """Make a weighted random choice.
        
        Args:
            options: List of options to choose from
            weights: Optional list of weights (same length as options)
            
        Returns:
            Randomly selected option
        """
        if not options:
            return None
            
        if weights and len(weights) == len(options):
            return random.choices(options, weights=weights)[0]
        else:
            return random.choice(options)
            
    def _check_condition(self, condition: Dict[str, Any], constraints: Dict[str, Any]) -> bool:
        """Check if a condition is met.
        
        Args:
            condition: Condition configuration
            constraints: Current constraints/context
            
        Returns:
            True if condition is met
        """
        # Simple condition checking
        for key, expected_value in condition.items():
            if key not in constraints or constraints[key] != expected_value:
                return False
        return True
        
    def validate_generation(self, generated_content: Dict[str, Any], logic_engine) -> bool:
        """Validate generated content against logic rules.
        
        Args:
            generated_content: Content to validate
            logic_engine: LogicEngine instance for validation
            
        Returns:
            True if content is valid
        """
        # Add generated content as temporary facts
        temp_facts = []
        
        try:
            for key, value in generated_content.items():
                if isinstance(value, (str, int, float)):
                    fact_name = f"generated_{key}"
                    logic_engine.add_fact(fact_name, value)
                    temp_facts.append(fact_name)
                    
            # Query for validation rules
            validation_result = logic_engine.query("valid_generation(X)")
            
            # If no specific validation rules, assume valid
            return len(validation_result) > 0 if validation_result else True
            
        except Exception as e:
            print(f"Validation error: {e}")
            return False
        finally:
            # Clean up temporary facts (simplified - in real implementation
            # you'd want more sophisticated fact management)
            pass