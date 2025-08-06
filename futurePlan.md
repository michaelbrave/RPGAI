# Future Plan: Intelligent RPG Assistant with Rules-Driven Guidance

## Executive Summary

The current RPG AI system has excellent foundations with pyDatalog logic engine, comprehensive game state management, and modular tools. However, the logic engine's true potential is underutilized. This plan transforms the system into an intelligent assistant that leverages the rules engine to provide guided experiences, automated validation, and context-aware help.

**Key Insight:** The pyDatalog system is already sophisticated enough to power an "expert system" for D&D rules. We need to build the intelligence layer that uses this foundation to guide users through complex workflows.

## Current State Analysis

### Strengths
- **Robust Logic Engine**: pyDatalog with comprehensive D&D 5e rules
- **Game State Integration**: Facts automatically sync with logic engine
- **Modular Architecture**: Clean separation of concerns
- **JSON-Based Rules**: Easy to extend and modify

### Gaps
- Logic engine mostly unused for decision-making
- No guidance or tutorial system
- Commands are isolated (no workflow chaining)
- No intelligent suggestions or validation
- No quest/objective tracking
- Missing context-aware help

## Phase 1: Intelligence Layer Foundation

### 1.1 Smart Command Router (`core/smart_router.py`)

**Purpose**: Analyze user intent and provide intelligent command routing and suggestions.

```python
class SmartRouter:
    """Intelligent command analysis and routing."""
    
    def analyze_command(self, command: str, context: GameState) -> CommandAnalysis
    def suggest_next_commands(self, context: GameState) -> List[str]
    def validate_command_preconditions(self, command: str, context: GameState) -> ValidationResult
    def detect_workflow_patterns(self, command_history: List[str]) -> WorkflowSuggestion
```

**Key Features:**
- Parse natural language commands using simple pattern matching
- Validate commands against current game state using logic engine
- Suggest logical next steps based on current context
- Detect common workflow patterns (character creation → dungeon → encounter)

### 1.2 Rules-Driven Guidance System (`core/guidance_engine.py`)

**Purpose**: Use pyDatalog rules to provide context-aware guidance and tutorials.

```python
class GuidanceEngine:
    """Rules-driven tutorial and guidance system."""
    
    def get_current_suggestions(self, context: GameState) -> List[Suggestion]
    def check_tutorial_progress(self, context: GameState) -> TutorialState
    def validate_action(self, action: str, context: GameState) -> ValidationResult
    def explain_rules(self, situation: str, context: GameState) -> Explanation
```

**Rules to Add** (`content/rules/guidance_rules.json`):
```json
{
  "predicates": [
    "tutorial_step", "completed_tutorial", "needs_guidance",
    "workflow_state", "prerequisite_met", "suggestion_priority",
    "rule_explanation", "context_help"
  ],
  "rules": [
    "needs_character <= not(has_player(_))",
    "needs_dungeon <= has_player(_) & not(current_location(_))",
    "ready_for_encounter <= has_player(_) & current_location(_) & not(active_encounter(_))",
    "tutorial_complete <= completed_tutorial(character_creation) & completed_tutorial(basic_dungeon) & completed_tutorial(first_encounter)"
  ]
}
```

### 1.3 Enhanced CLI with Guided Mode (`core/guided_cli.py`)

**Purpose**: Extend CLI with intelligent guidance and tutorial modes.

**New Commands:**
- `guide start` - Begin guided tutorial
- `guide status` - Show current progress and suggestions
- `guide explain <topic>` - Context-aware rule explanations
- `suggest` - Get suggestions for next actions
- `workflow <name>` - Start a predefined workflow

**Enhanced Prompt:**
```
DM [Session: New Player | Suggestions: 2]> 
```

## Phase 2: Intelligent Tutorial System

### 2.1 Guided Getting Started Experience

**Tutorial Workflow** (managed by logic engine):

1. **Character Creation Guided Flow**
   ```
   Guide: "Welcome! Let's create your first character."
   Guide: "Use 'character create' to generate a random character, or 'character create method=guided' for step-by-step creation."
   [After character creation]
   Guide: "Great! Your fighter has 16 Strength. That gives them a +3 attack bonus. Try 'character explain stats' to learn more."
   ```

2. **Dungeon Creation Flow**
   ```
   Guide: "Now let's create somewhere to adventure! Try 'dungeon create theme=crypt rooms=5'."
   [After dungeon creation]
   Guide: "Your crypt is ready! Use 'dungeon explore' to begin, or 'state' to see your current situation."
   ```

3. **First Encounter Flow**
   ```
   Guide: "You've entered the Dusty Antechamber. Try 'generate encounter' to see what's here."
   [After encounter generation]
   Guide: "Roll initiative! Use 'roll 1d20+2' (your Dex modifier). Combat will be resolved step by step."
   ```

### 2.2 Tutorial Rules and State Tracking

**Tutorial State Logic** (using pyDatalog):
```prolog
% Tutorial progression rules
tutorial_step(character_creation, 1) <= not(has_player(_))
tutorial_step(basic_dungeon, 2) <= has_player(_) & completed_tutorial(character_creation)
tutorial_step(first_encounter, 3) <= current_location(_) & completed_tutorial(basic_dungeon)

% Context-sensitive help
needs_help(character_stats) <= has_player(P) & not(understood_concept(character_stats))
needs_help(dice_rolling) <= command_history(roll, Count) & (Count < 3)

% Smart suggestions
suggest_command(character_create) <= tutorial_step(character_creation, _)
suggest_command(dungeon_create) <= tutorial_step(basic_dungeon, _)
suggest_command(generate_encounter) <= tutorial_step(first_encounter, _) & current_location(_)
```

### 2.3 Context-Aware Help System

**Features:**
- Dynamically generated help based on current game state
- Rule explanations with examples from current context
- "Why can't I do X?" explanations using logic engine

**Examples:**
```
DM> help attack
Guide: "Attack rolls use 1d20 + ability modifier + proficiency bonus."
Guide: "Your fighter Thorin has +3 Str modifier and +2 proficiency = +5 total."
Guide: "Try: roll 1d20+5 to attack"

DM> why can't I cast fireball
Guide: "Checking requirements for Fireball..."
Guide: "✗ You need to be a spellcaster (you're a Fighter)"
Guide: "✗ Fireball requires 3rd level spell slots"
Guide: "Suggestion: Try 'character create class=wizard' for a spellcaster"
```

## Phase 3: Advanced Intelligence Features

### 3.1 Quest and Objective Tracking

**Quest Logic System** (`content/rules/quest_rules.json`):
```json
{
  "predicates": [
    "quest_active", "quest_completed", "objective_met", 
    "quest_prerequisite", "quest_reward", "quest_progress"
  ],
  "rules": [
    "quest_available(clear_crypt) <= current_location(crypt_entrance) & has_player(_)",
    "objective_met(kill_skeleton_lord) <= defeated_enemy(skeleton_lord)",
    "quest_progress(clear_crypt, 75) <= objective_met(kill_skeleton_lord) & not(quest_completed(clear_crypt))"
  ]
}
```

**Features:**
- Automatic quest detection based on location and actions
- Progress tracking using logic rules
- Dynamic objective generation
- Reward calculation based on completion

### 3.2 Intelligent NPC Behavior

**NPC AI System** using logic rules:
```prolog
% NPC reaction rules
npc_attitude(guard, hostile) <= player_stat(_, alignment, chaotic_evil)
npc_attitude(merchant, friendly) <= has_item(gold) & inventory_value(_, Value) & (Value > 100)

% NPC action selection
npc_action(guard, attack) <= npc_attitude(guard, hostile) & player_in_location(guardhouse)
npc_action(merchant, offer_trade) <= npc_attitude(merchant, friendly)

% Dialogue options
dialogue_available(persuasion) <= player_stat(_, charisma, Cha) & (Cha >= 14)
dialogue_available(intimidation) <= player_stat(_, strength, Str) & (Str >= 16)
```

### 3.3 Dynamic Difficulty Adjustment

**Adaptive Challenge System:**
```prolog
% Difficulty assessment
party_power_level(Level) <= avg_player_level(Level) & party_size(Size) & equipment_level(EquipLvl)

% Encounter scaling
encounter_difficulty(easy) <= party_power_level(Level) & encounter_cr(CR) & (CR < Level - 1)
encounter_difficulty(hard) <= party_power_level(Level) & encounter_cr(CR) & (CR > Level + 1)

% Automatic adjustments
suggest_encounter_adjustment(add_minions) <= encounter_difficulty(easy)
suggest_encounter_adjustment(reduce_hp) <= encounter_difficulty(hard)
```

### 3.4 Workflow Automation

**Predefined Workflows:**
1. **Complete Adventure Setup**
   ```
   workflow adventure
   → character create (if needed)
   → dungeon create theme=random
   → populate encounters
   → set objectives
   → begin exploration
   ```

2. **Combat Resolution**
   ```
   workflow combat
   → roll initiative (all participants)
   → determine turn order
   → prompt for actions each turn
   → apply damage/effects
   → check victory conditions
   ```

3. **Level Up Process**
   ```
   workflow levelup
   → calculate XP gained
   → check level requirements
   → prompt for class features
   → update stats
   → validate new abilities
   ```

## Phase 4: Advanced Rule Integration

### 4.1 Comprehensive Rule Validation

**Real-time Validation:**
- Character creation validates race/class combinations
- Spell casting checks slots and components
- Equipment use validates class restrictions
- Movement validates encumbrance and terrain

**Rule Conflict Detection:**
- Identify contradictory rules or situations
- Suggest resolutions based on D&D precedence
- Allow DM override with explanation

### 4.2 Natural Language Rule Queries

**Enhanced Query System:**
```
DM> explain armor class
System: "Armor Class = 10 + Dex modifier + armor bonus + shield bonus + other modifiers"
System: "Your fighter Thorin: 10 + 1 (Dex) + 6 (Chain Mail) = AC 17"

DM> what spells can I cast?
System: "Based on your Wizard level 3 with Intelligence 16:"
System: "• 1st level (4 slots): Magic Missile, Shield, Detect Magic"
System: "• 2nd level (2 slots): Misty Step, Web"
```

### 4.3 Rule Learning and Adaptation

**Features:**
- Track which rules players struggle with
- Provide targeted explanations and practice
- Adapt guidance based on player experience level
- Learn from DM house rules and preferences

## Phase 5: Advanced Interface Features

### 5.1 Contextual Command Completion

**Smart Auto-complete:**
```
DM> roll 1d20 + [TAB]
Suggestions: +5 (your attack bonus), +3 (your Str modifier), +2 (proficiency)

DM> cast [TAB]
Available spells: Magic Missile (1st, 3 slots), Shield (1st, 3 slots), Misty Step (2nd, 2 slots)
```

### 5.2 Rich Text Output with Rule References

**Enhanced Display:**
```
🏰 Encounter Generated: 2 Goblins (CR 1/4 each)
═══════════════════════════════════════════════
Initiative Order:
  1. Thorin the Fighter (rolled 18)
  2. Goblin #1 (rolled 12)
  3. Goblin #2 (rolled 8)

📖 Rule Reference: Initiative = 1d20 + Dex modifier
💡 Tip: You can attack with +5 bonus (Str +3, Prof +2)
```

### 5.3 Session Management and History

**Features:**
- Automatic session logging with decision points
- Replay command sequences
- Save/load game states with rule context
- Export session summaries and rule usage statistics

## Implementation Roadmap

### Phase 1 (Foundation) - 2-3 weeks
1. Implement SmartRouter and GuidanceEngine
2. Add tutorial rules to logic engine
3. Create guided CLI mode
4. Basic getting started tutorial

### Phase 2 (Tutorial System) - 2 weeks  
1. Complete tutorial workflows
2. Context-aware help system
3. Tutorial progress tracking
4. Enhanced error messages and suggestions

### Phase 3 (Intelligence) - 3-4 weeks
1. Quest tracking system
2. NPC behavior rules
3. Dynamic difficulty adjustment
4. Workflow automation

### Phase 4 (Advanced Rules) - 2-3 weeks
1. Comprehensive validation
2. Natural language queries
3. Rule conflict detection
4. Learning and adaptation

### Phase 5 (Interface) - 1-2 weeks
1. Command completion
2. Rich text output
3. Session management
4. Export and reporting

## Success Metrics

### User Experience
- New users can complete basic adventure in <30 minutes
- 90% reduction in "how do I..." questions
- Automatic rule validation catches 95% of invalid actions
- Context-aware help resolves 80% of rules questions

### Technical Excellence
- All game actions validated through logic engine
- Tutorial completion tracked via pyDatalog rules
- Zero manual rule lookups during guided sessions
- Seamless workflow transitions

## Technical Considerations

### Performance
- Logic engine queries should remain <100ms
- Rule base should scale to 1000+ rules
- Memory usage <500MB for typical session

### Extensibility
- New tutorial steps definable in JSON
- Custom workflows through rule definition
- Pluggable NPC behavior systems
- Modular intelligence components

### Data Requirements

**New Rule Files:**
- `guidance_rules.json` - Tutorial and guidance logic
- `quest_rules.json` - Quest and objective tracking
- `npc_rules.json` - NPC behavior and dialogue
- `workflow_rules.json` - Automated sequence definitions
- `validation_rules.json` - Comprehensive D&D rule validation

**Enhanced Templates:**
- Tutorial step definitions with trigger conditions
- Workflow templates with branching logic
- NPC personality and behavior templates
- Quest and objective generation templates

## Conclusion

This plan transforms the RPG AI from a collection of tools into an intelligent assistant that truly understands D&D rules and can guide users through complex scenarios. The pyDatalog foundation provides the perfect expert system architecture - we just need to build the intelligence layer that makes full use of its capabilities.

The result will be a system that feels like having an experienced DM assistant who knows all the rules, remembers everything, and can guide new players through their first adventures while remaining powerful enough for experienced users.