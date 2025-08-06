"""Tests for the tool system."""

import pytest
import tempfile
from pathlib import Path

from dm_assistant.tools.tool_manager import DMTool, ToolManager
from dm_assistant.tools.dice_roller.plugin import DiceRoller


class MockTool(DMTool):
    """Mock tool for testing."""
    
    def __init__(self):
        super().__init__()
        self.name = "mock_tool"
        self.description = "A mock tool for testing"
        self.capabilities = ["test_command", "another_command"]
        
    def execute(self, command, **kwargs):
        if command == "test_command":
            return {"result": "test_success", "args": kwargs}
        elif command == "another_command":
            return {"result": "another_success"}
        else:
            raise ValueError(f"Unknown command: {command}")


class TestDMTool:
    """Test cases for DMTool base class."""
    
    def test_initialization(self):
        """Test DMTool initialization."""
        tool = MockTool()
        
        assert tool.name == "mock_tool"
        assert tool.description == "A mock tool for testing"
        assert "test_command" in tool.capabilities
        assert "another_command" in tool.capabilities
        
    def test_get_help(self):
        """Test getting help text."""
        tool = MockTool()
        help_text = tool.get_help()
        
        assert "mock_tool" in help_text
        assert "A mock tool for testing" in help_text
        assert "test_command" in help_text
        
    def test_validate_command(self):
        """Test command validation."""
        tool = MockTool()
        
        assert tool.validate_command("test_command") is True
        assert tool.validate_command("another_command") is True
        assert tool.validate_command("invalid_command") is False


class TestToolManager:
    """Test cases for ToolManager."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.tools_path = Path(self.temp_dir)
        
    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir)
        
    def test_initialization(self):
        """Test ToolManager initialization."""
        manager = ToolManager(str(self.tools_path))
        
        assert manager.tools == {}
        assert manager.tools_directory == self.tools_path
        
    def test_register_tool(self):
        """Test registering a tool."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        
        manager.register_tool(tool)
        
        assert "mock_tool" in manager.tools
        assert manager.tools["mock_tool"] is tool
        
    def test_register_tool_no_name(self):
        """Test registering a tool without a name."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        tool.name = ""  # Clear the name
        
        manager.register_tool(tool)
        
        # Should not be registered
        assert "mock_tool" not in manager.tools
        assert len(manager.tools) == 0
        
    def test_unregister_tool(self):
        """Test unregistering a tool."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        
        manager.register_tool(tool)
        assert "mock_tool" in manager.tools
        
        result = manager.unregister_tool("mock_tool")
        assert result is True
        assert "mock_tool" not in manager.tools
        
    def test_unregister_nonexistent_tool(self):
        """Test unregistering a nonexistent tool."""
        manager = ToolManager(str(self.tools_path))
        
        result = manager.unregister_tool("nonexistent_tool")
        assert result is False
        
    def test_execute_tool(self):
        """Test executing a tool command."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        result = manager.execute_tool("mock_tool", "test_command", arg1="value1")
        
        assert result["result"] == "test_success"
        assert result["args"]["arg1"] == "value1"
        
    def test_execute_tool_not_found(self):
        """Test executing command on nonexistent tool."""
        manager = ToolManager(str(self.tools_path))
        
        with pytest.raises(ValueError, match="Tool not found"):
            manager.execute_tool("nonexistent_tool", "test_command")
            
    def test_execute_unsupported_command(self):
        """Test executing unsupported command."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        with pytest.raises(ValueError, match="Command .* not supported"):
            manager.execute_tool("mock_tool", "unsupported_command")
            
    def test_get_tool(self):
        """Test getting a tool instance."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        retrieved_tool = manager.get_tool("mock_tool")
        assert retrieved_tool is tool
        
        nonexistent_tool = manager.get_tool("nonexistent")
        assert nonexistent_tool is None
        
    def test_list_tools(self):
        """Test listing tools."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        tools_info = manager.list_tools()
        
        assert "mock_tool" in tools_info
        assert tools_info["mock_tool"]["description"] == "A mock tool for testing"
        assert "test_command" in tools_info["mock_tool"]["capabilities"]
        
    def test_get_tool_names(self):
        """Test getting tool names."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        names = manager.get_tool_names()
        assert "mock_tool" in names
        
    def test_find_tools_with_capability(self):
        """Test finding tools by capability."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        tools = manager.find_tools_with_capability("test_command")
        assert "mock_tool" in tools
        
        tools = manager.find_tools_with_capability("nonexistent_capability")
        assert len(tools) == 0
        
    def test_get_help_for_tool(self):
        """Test getting help for specific tool."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        help_text = manager.get_help_for_tool("mock_tool")
        assert "mock_tool" in help_text
        
        help_text = manager.get_help_for_tool("nonexistent")
        assert "not found" in help_text
        
    def test_get_all_help(self):
        """Test getting help for all tools."""
        manager = ToolManager(str(self.tools_path))
        tool = MockTool()
        manager.register_tool(tool)
        
        help_text = manager.get_all_help()
        assert "mock_tool" in help_text
        
    def test_get_all_help_no_tools(self):
        """Test getting help when no tools are registered."""
        manager = ToolManager(str(self.tools_path))
        
        help_text = manager.get_all_help()
        assert "No tools registered" in help_text


class TestDiceRoller:
    """Test cases for DiceRoller tool."""
    
    def test_initialization(self):
        """Test DiceRoller initialization."""
        roller = DiceRoller()
        
        assert roller.name == "dice_roller"
        assert "roll" in roller.capabilities
        assert "advantage" in roller.capabilities
        assert "disadvantage" in roller.capabilities
        
    def test_parse_dice_notation_simple(self):
        """Test parsing simple dice notation."""
        roller = DiceRoller()
        
        num_dice, die_type, modifier = roller.parse_dice_notation("1d20")
        assert num_dice == 1
        assert die_type == 20
        assert modifier == 0
        
    def test_parse_dice_notation_with_modifier(self):
        """Test parsing dice notation with modifier."""
        roller = DiceRoller()
        
        num_dice, die_type, modifier = roller.parse_dice_notation("3d6+2")
        assert num_dice == 3
        assert die_type == 6
        assert modifier == 2
        
        num_dice, die_type, modifier = roller.parse_dice_notation("2d8-1")
        assert num_dice == 2
        assert die_type == 8
        assert modifier == -1
        
    def test_parse_dice_notation_invalid(self):
        """Test parsing invalid dice notation."""
        roller = DiceRoller()
        
        with pytest.raises(ValueError):
            roller.parse_dice_notation("invalid")
            
        with pytest.raises(ValueError):
            roller.parse_dice_notation("0d6")
            
        with pytest.raises(ValueError):
            roller.parse_dice_notation("1d0")
            
    def test_roll_dice(self):
        """Test basic dice rolling."""
        roller = DiceRoller()
        
        rolls = roller.roll_dice(3, 6)
        
        assert len(rolls) == 3
        assert all(1 <= roll <= 6 for roll in rolls)
        
    def test_execute_roll(self):
        """Test executing roll command."""
        roller = DiceRoller()
        
        result = roller.execute("roll", dice="1d20+5")
        
        assert "notation" in result
        assert "rolls" in result
        assert "modifier" in result
        assert "total" in result
        assert result["modifier"] == 5
        
    def test_execute_advantage(self):
        """Test executing advantage roll."""
        roller = DiceRoller()
        
        result = roller.execute("advantage", dice="1d20")
        
        assert result["type"] == "advantage"
        assert "rolls" in result
        assert len(result["rolls"]) == 2
        assert "chosen_total" in result
        assert "discarded_total" in result
        
    def test_execute_disadvantage(self):
        """Test executing disadvantage roll."""
        roller = DiceRoller()
        
        result = roller.execute("disadvantage", dice="1d20")
        
        assert result["type"] == "disadvantage"
        assert "rolls" in result
        assert len(result["rolls"]) == 2
        assert "chosen_total" in result
        assert "discarded_total" in result
        
    def test_execute_custom(self):
        """Test executing custom roll."""
        roller = DiceRoller()
        
        result = roller.execute("custom", count=2, sides=10, modifier=3)
        
        assert result["type"] == "custom"
        assert result["count"] == 2
        assert result["sides"] == 10
        assert result["modifier"] == 3
        assert "rolls" in result
        assert "total" in result
        
    def test_execute_stats(self):
        """Test executing ability score generation."""
        roller = DiceRoller()
        
        result = roller.execute("stats", method="standard")
        
        assert result["method"] == "standard"
        assert "scores" in result
        assert len(result["scores"]) == 6
        assert all(3 <= score <= 18 for score in result["scores"])
        
    def test_roll_4d6_drop_lowest(self):
        """Test 4d6 drop lowest method."""
        roller = DiceRoller()
        
        result = roller._roll_4d6_drop_lowest()
        
        assert "rolls" in result
        assert "kept" in result
        assert "dropped" in result
        assert "total" in result
        assert len(result["rolls"]) == 4
        assert len(result["kept"]) == 3
        assert 3 <= result["total"] <= 18