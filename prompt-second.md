# RPG AI Enhancement: Character Creation & Advanced Dungeon Tools

## Project Overview

Enhance the existing D&D Dungeon Master Assistant with two critical new tools to make the system more complete and engaging:

1. **Character Creation Tool** - Generate NPCs and player characters with full stats, backgrounds, and equipment
2. **Advanced Dungeon Creation Tool** - Enhanced dungeon generation with themes, interconnected layouts, and treasure

Both tools should integrate seamlessly with the existing architecture and leverage the current `dice_roller` and `room_generator` tools.

## Implementation Requirements

### 1. Character Creation Tool (`tools/character_creator/`)

#### Purpose
Generate complete D&D characters including stats, race, class, background, equipment, and personality traits.

#### Architecture
```
tools/character_creator/
├── __init__.py
├── plugin.py              # Main CharacterCreator class
├── data.json              # Character generation data
└── templates/
    ├── races.json          # Race templates with modifiers
    ├── classes.json        # Class templates with features  
    ├── backgrounds.json    # Background templates
    ├── equipment.json      # Starting equipment sets
    └── personality.json    # Personality traits, bonds, flaws
```

#### Core Capabilities
- `generate_character` - Create a complete random character
- `generate_npc` - Create NPCs with specific roles/purposes
- `roll_stats` - Generate ability scores using various methods
- `assign_race` - Apply racial bonuses and features
- `assign_class` - Apply class features and proficiencies
- `assign_background` - Apply background skills and equipment
- `generate_personality` - Create personality traits, ideals, bonds, flaws
- `equip_character` - Generate starting equipment based on class/background

#### Key Features

**Stat Generation Methods:**
- Standard (4d6 drop lowest)
- Point buy (27-point system)
- Heroic (4d6 drop lowest, reroll 1s)
- Elite array (15, 14, 13, 12, 10, 8)

**Character Customization:**
- Level 1-5 support
- All core D&D 5e races (Human, Elf, Dwarf, Halfling, etc.)
- All core classes (Fighter, Wizard, Rogue, Cleric, etc.)
- Backgrounds with appropriate skills and equipment
- Personality generation (traits, ideals, bonds, flaws)

**Integration Requirements:**
- Use `dice_roller` for all stat generation and random selections
- Store character data in game state via `GameState` class
- Support saving/loading character templates
- Generate characters that work with existing logic engine rules

#### Command Examples
```
character create                           # Generate random level 1 character
character create level=3 race=elf class=wizard    # Specific parameters
character npc role=merchant level=2       # Generate NPC for specific role
character stats method=point_buy          # Just roll stats
character save name="Gandalf the Grey"    # Save to game state
```

### 2. Advanced Dungeon Creation Tool (`tools/dungeon_architect/`)

#### Purpose
Create complete dungeons with themes, intelligent layouts, treasure placement, and encounters that build on the existing `room_generator`.

#### Architecture
```
tools/dungeon_architect/
├── __init__.py
├── plugin.py              # Main DungeonArchitect class  
├── data.json              # Dungeon generation parameters
└── templates/
    ├── themes.json         # Dungeon themes (crypt, castle, mine, etc.)
    ├── layouts.json        # Room connection patterns
    ├── treasures.json      # Treasure generation tables
    └── encounters.json     # Enhanced encounter templates
```

#### Core Capabilities
- `create_dungeon` - Generate complete themed dungeons
- `design_layout` - Create intelligent room connections
- `place_treasures` - Distribute treasure throughout dungeon
- `populate_encounters` - Place encounters with escalating difficulty  
- `add_secrets` - Hidden rooms, passages, and surprises
- `generate_boss` - Create climactic boss encounters
- `theme_dungeon` - Apply consistent theming throughout

#### Key Features

**Dungeon Themes:**
- Ancient Crypt (undead, dark magic, burial treasures)
- Abandoned Mine (dwarven ruins, cave-ins, mineral wealth)
- Wizard's Tower (magical traps, arcane creatures, spell components)
- Bandit Stronghold (human enemies, stolen goods, fortifications)
- Natural Cave (beasts, environmental hazards, natural treasures)

**Intelligent Layout Generation:**
- Branching paths with multiple routes to objectives
- Dead ends with rewards
- Secret passages and hidden rooms
- Logical room progression (entrance → challenges → climax)
- Multiple difficulty paths for different party approaches

**Enhanced Features:**
- Treasure placement based on encounter difficulty
- Boss room generation with thematic final encounters
- Environmental hazards and traps
- Story elements and quest hooks
- Scalable difficulty based on party level

#### Integration Requirements
- Use existing `room_generator` for individual room creation
- Use `dice_roller` for all random generation
- Leverage `character_creator` for generating dungeon inhabitants
- Integration with logic engine for encounter balancing
- Save complete dungeons to game state

#### Command Examples
```
dungeon create theme=crypt rooms=12 party_level=3    # Themed dungeon
dungeon layout type=branching complexity=medium     # Just the layout
dungeon populate encounters=balanced treasures=rich # Add content to existing
dungeon boss theme=necromancer level=5              # Generate boss encounter
```

### 3. Integration Specifications

#### Shared Dependencies
Both tools must integrate with existing architecture:

**Use Existing Tools:**
- `dice_roller` for all random generation
- `room_generator` for basic room templates (dungeon_architect)
- `logic_engine` for rule validation and character stat calculations
- `game_state` for persistent storage

**JSON Template System:**
- Follow existing template patterns from `room_generator`
- Use weighted random selection with `random_choice` patterns
- Support conditional generation based on constraints
- Validate all generated content against JSON schemas

**CLI Integration:**
- Add commands to existing CLI interface
- Consistent help system and error handling
- Support for both interactive and batch generation

### 4. Implementation Plan

#### Phase 1: Character Creator Foundation
1. Create basic `CharacterCreator` class inheriting from `DMTool`
2. Implement stat generation methods using `dice_roller`
3. Create race and class JSON templates with modifiers
4. Basic character generation without equipment

#### Phase 2: Character Creator Enhancement  
1. Add background and personality generation
2. Implement equipment assignment system
3. Add NPC generation with roles
4. Integration with game state for character storage

#### Phase 3: Dungeon Architect Foundation
1. Create `DungeonArchitect` class inheriting from `DMTool`  
2. Design layout generation algorithms
3. Create theme templates with consistent styling
4. Basic dungeon generation using existing room templates

#### Phase 4: Dungeon Architect Enhancement
1. Add intelligent treasure placement
2. Implement encounter balancing and progression
3. Add secret rooms and environmental features
4. Boss encounter generation system

#### Phase 5: Integration & Polish
1. Cross-tool integration (characters populate dungeons)
2. Enhanced CLI commands and help system
3. Comprehensive testing of both tools
4. Documentation and usage examples

### 5. Success Criteria

**Character Creator:**
- Generate balanced characters suitable for play
- All stat methods produce valid D&D 5e characters
- NPCs have appropriate abilities for their roles
- Characters integrate properly with existing game state
- Full equipment and personality generation works

**Dungeon Architect:**
- Dungeons have logical, navigable layouts
- Encounters scale appropriately with party level  
- Treasure placement feels rewarding and balanced
- Themes are consistently applied throughout
- Integration with existing room generator is seamless

**Overall System:**
- New tools work with existing CLI interface
- All random generation uses dice_roller consistently
- Generated content validates against existing rule system
- Tools can be used together (characters populate dungeons)
- Performance remains acceptable for real-time DM use

### 6. File Structure After Implementation

```
dm_assistant/
├── tools/
│   ├── dice_roller/           # Existing - enhanced usage
│   ├── room_generator/        # Existing - used by dungeon_architect  
│   ├── character_creator/     # NEW - complete character generation
│   │   ├── plugin.py
│   │   ├── data.json
│   │   └── templates/
│   │       ├── races.json
│   │       ├── classes.json
│   │       ├── backgrounds.json
│   │       ├── equipment.json
│   │       └── personality.json
│   └── dungeon_architect/     # NEW - advanced dungeon creation
│       ├── plugin.py
│       ├── data.json
│       └── templates/
│           ├── themes.json
│           ├── layouts.json
│           ├── treasures.json
│           └── encounters.json
```

### 7. Development Notes

- Maintain existing code style and patterns
- Use type hints throughout
- Include comprehensive docstrings
- Write tests for each new tool
- Keep JSON schemas strict but extensible
- Focus on clean separation between tools while allowing integration
- Prioritize DM usability - tools should enhance gameplay, not complicate it

This enhancement will transform the basic DM assistant into a comprehensive toolkit capable of generating complete adventures with characters, dungeons, and encounters that work together seamlessly.