"""
AI Dungeon Master - Game Engine
Handles AI interaction, game state, and dice mechanics
"""

import google.generativeai as genai
import random
import re
import json
from typing import Dict, List, Optional, Tuple


class DiceRoller:
    """Handles all dice rolling mechanics for skill checks"""
    
    @staticmethod
    def roll(dice_notation: str = "1d20") -> Tuple[int, List[int]]:
        """
        Roll dice using standard notation (e.g., '2d6', '1d20+5')
        Returns: (total, list of individual rolls)
        """
        # Parse dice notation
        match = re.match(r'(\d+)d(\d+)([\+\-]\d+)?', dice_notation)
        if not match:
            return 0, []
        
        num_dice = int(match.group(1))
        dice_sides = int(match.group(2))
        modifier = int(match.group(3)) if match.group(3) else 0
        
        rolls = [random.randint(1, dice_sides) for _ in range(num_dice)]
        total = sum(rolls) + modifier
        
        return total, rolls
    
    @staticmethod
    def skill_check(difficulty: int = 10, modifier: int = 0) -> Tuple[bool, int, str]:
        """
        Perform a d20 skill check
        Returns: (success, roll_result, description)
        """
        roll, rolls = DiceRoller.roll("1d20")
        total = roll + modifier
        success = total >= difficulty
        
        if rolls[0] == 20:
            return True, total, "CRITICAL SUCCESS! 🎲"
        elif rolls[0] == 1:
            return False, total, "CRITICAL FAILURE! 💀"
        elif success:
            return True, total, "Success!"
        else:
            return False, total, "Failure!"


class GameState:
    """Tracks player stats, inventory, and game history"""
    
    def __init__(self, character_class: str = "Adventurer"):
        self.character_class = character_class
        self.character_name = "Hero"
        self.health = 100
        self.max_health = 100
        self.mana = 50
        self.max_mana = 50
        self.stamina = 100
        self.max_stamina = 100
        self.inventory = self._get_starting_inventory(character_class)
        self.gold = 10
        self.experience = 0
        self.level = 1
        self.chat_history = []
        self.location = "Dark Forest Entrance"
        self.stats = self._get_starting_stats(character_class)
        self.skills = self._get_starting_skills(character_class)
        self.quests = []
        self.achievements = []
        self.kills = 0
        self.deaths = 0
    
    def _get_starting_inventory(self, character_class: str) -> list:
        """Get starting items based on class"""
        inventories = {
            "Warrior": ["Iron Sword", "Wooden Shield", "Health Potion"],
            "Mage": ["Wooden Staff", "Spell Book", "Mana Potion"],
            "Rogue": ["Twin Daggers", "Lockpick Set", "Smoke Bomb"],
            "Cleric": ["Mace", "Holy Symbol", "Healing Herbs"],
            "Adventurer": ["Rusty Sword", "Torch", "Rope"]
        }
        return inventories.get(character_class, inventories["Adventurer"]).copy()
    
    def _get_starting_stats(self, character_class: str) -> dict:
        """Get starting stats based on class"""
        stat_templates = {
            "Warrior": {"strength": 15, "dexterity": 10, "intelligence": 8, "charisma": 10, "constitution": 14},
            "Mage": {"strength": 8, "dexterity": 10, "intelligence": 15, "charisma": 12, "constitution": 10},
            "Rogue": {"strength": 10, "dexterity": 15, "intelligence": 12, "charisma": 10, "constitution": 10},
            "Cleric": {"strength": 10, "dexterity": 10, "intelligence": 12, "charisma": 14, "constitution": 12},
            "Adventurer": {"strength": 10, "dexterity": 10, "intelligence": 10, "charisma": 10, "constitution": 10}
        }
        return stat_templates.get(character_class, stat_templates["Adventurer"]).copy()
    
    def _get_starting_skills(self, character_class: str) -> list:
        """Get starting skills based on class"""
        skill_templates = {
            "Warrior": ["Power Strike", "Defensive Stance", "Battle Cry"],
            "Mage": ["Fireball", "Ice Shield", "Detect Magic"],
            "Rogue": ["Sneak Attack", "Pick Lock", "Dodge"],
            "Cleric": ["Heal", "Divine Protection", "Turn Undead"],
            "Adventurer": ["Quick Thinking", "Survival Instinct"]
        }
        return skill_templates.get(character_class, skill_templates["Adventurer"]).copy()
    
    def add_item(self, item: str):
        """Add item to inventory"""
        self.inventory.append(item)
    
    def remove_item(self, item: str) -> bool:
        """Remove item from inventory, returns True if successful"""
        if item in self.inventory:
            self.inventory.remove(item)
            return True
        return False
    
    def take_damage(self, amount: int):
        """Reduce health by amount"""
        self.health = max(0, self.health - amount)
    
    def heal(self, amount: int):
        """Increase health by amount (up to max)"""
        self.health = min(self.max_health, self.health + amount)
    
    def add_experience(self, amount: int):
        """Add experience and level up if needed"""
        self.experience += amount
        # Level up every 100 XP
        new_level = (self.experience // 100) + 1
        if new_level > self.level:
            self.level = new_level
            self.max_health += 10
            self.health = self.max_health
            return True
        return False
    
    def is_alive(self) -> bool:
        """Check if player is still alive"""
        return self.health > 0
    
    def to_dict(self) -> dict:
        """Convert state to dictionary for saving"""
        return {
            "character_class": self.character_class,
            "character_name": self.character_name,
            "health": self.health,
            "max_health": self.max_health,
            "mana": self.mana,
            "max_mana": self.max_mana,
            "stamina": self.stamina,
            "max_stamina": self.max_stamina,
            "inventory": self.inventory,
            "gold": self.gold,
            "experience": self.experience,
            "level": self.level,
            "chat_history": self.chat_history,
            "location": self.location,
            "stats": self.stats,
            "skills": self.skills,
            "quests": self.quests,
            "achievements": self.achievements,
            "kills": self.kills,
            "deaths": self.deaths
        }
    
    def from_dict(self, data: dict):
        """Load state from dictionary"""
        self.character_class = data.get("character_class", "Adventurer")
        self.character_name = data.get("character_name", "Hero")
        self.health = data.get("health", 100)
        self.max_health = data.get("max_health", 100)
        self.mana = data.get("mana", 50)
        self.max_mana = data.get("max_mana", 50)
        self.stamina = data.get("stamina", 100)
        self.max_stamina = data.get("max_stamina", 100)
        self.inventory = data.get("inventory", [])
        self.gold = data.get("gold", 0)
        self.experience = data.get("experience", 0)
        self.level = data.get("level", 1)
        self.chat_history = data.get("chat_history", [])
        self.location = data.get("location", "Unknown")
        self.stats = data.get("stats", {
            "strength": 10, "dexterity": 10, 
            "intelligence": 10, "charisma": 10, "constitution": 10
        })
        self.skills = data.get("skills", [])
        self.quests = data.get("quests", [])
        self.achievements = data.get("achievements", [])
        self.kills = data.get("kills", 0)
        self.deaths = data.get("deaths", 0)


class AIDungeonMaster:
    """Main game engine that interfaces with Gemini API"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        
        # Use Gemini 2.5 Flash (latest free tier model)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash')
        self.chat = None
        self.game_state = GameState()
        
        self.system_prompt = """You are an expert Dungeon Master for a fantasy RPG game. 

IMPORTANT RULES:
1. You must RESPECT dice roll results provided by the system. When you see "[DICE ROLL: ...]", incorporate that outcome into your narration.
2. At the end of EVERY response, include a DATA BLOCK in this exact format:

---GAME_DATA---
HEALTH_CHANGE: [number, can be negative, or 0]
GOLD_CHANGE: [number, can be negative, or 0]
XP_CHANGE: [number, positive or 0]
ITEMS_GAINED: [comma-separated list or "none"]
ITEMS_LOST: [comma-separated list or "none"]
LOCATION: [current location name]
---END_DATA---

3. Be creative, dramatic, and engaging. Describe scenes vividly.
4. Create challenging situations that require player choices.
5. Your story should have consequences - actions matter!
6. Keep responses to 2-4 paragraphs for pacing.

Remember: The dice determine success/failure of actions, you narrate the outcomes!"""
    
    def start_new_game(self, character_class: str = "Adventurer", character_name: str = "Hero") -> str:
        """Initialize a new game session"""
        self.game_state = GameState(character_class)
        self.game_state.character_name = character_name
        self.chat = self.model.start_chat(history=[])
        
        initial_prompt = f"""{self.system_prompt}

Begin a new adventure! The player is {character_name}, a level 1 {character_class} starting their journey. 
Set the scene dramatically and present the player with their first choice.

Character Info:
- Name: {character_name}
- Class: {character_class}
- Health: {self.game_state.health}/{self.game_state.max_health}
- Mana: {self.game_state.mana}/{self.game_state.max_mana}
- Level: {self.game_state.level}
- Stats: {self.game_state.stats}
- Skills: {', '.join(self.game_state.skills)}
- Inventory: {', '.join(self.game_state.inventory)}
- Gold: {self.game_state.gold}"""
        
        response = self.chat.send_message(initial_prompt)
        story_text, data = self._parse_response(response.text)
        self._apply_game_data(data)
        
        # Store in history
        self.game_state.chat_history.append({
            "role": "assistant",
            "content": response.text
        })
        
        return story_text
    
    def process_action(self, action: str, skill_check: Optional[Tuple[bool, int, str]] = None) -> str:
        """
        Process player action and get AI response
        skill_check: Optional tuple of (success, roll, description) from dice roll
        """
        # Build the message with dice result if provided
        message = f"Player action: {action}"
        
        if skill_check:
            success, roll, desc = skill_check
            message += f"\n\n[DICE ROLL: {roll} - {desc} ({'SUCCESS' if success else 'FAILURE'})]"
            message += f"\nYou MUST incorporate this dice result into your response. The player {'SUCCEEDS' if success else 'FAILS'} at their action."
        
        message += f"\n\nCurrent player state:\n- Health: {self.game_state.health}/{self.game_state.max_health}\n- Inventory: {', '.join(self.game_state.inventory)}\n- Gold: {self.game_state.gold}\n- Location: {self.game_state.location}"
        
        # Send to AI
        response = self.chat.send_message(message)
        
        # Store in history
        self.game_state.chat_history.append({
            "role": "user",
            "content": action
        })
        self.game_state.chat_history.append({
            "role": "assistant",
            "content": response.text
        })
        
        # Parse and apply game data
        story_text, data = self._parse_response(response.text)
        self._apply_game_data(data)
        
        return story_text
    
    def _parse_response(self, response: str) -> Tuple[str, Dict]:
        """Extract story text and game data from AI response"""
        # Look for data block
        data_pattern = r'---GAME_DATA---(.*?)---END_DATA---'
        match = re.search(data_pattern, response, re.DOTALL)
        
        if match:
            data_text = match.group(1)
            story_text = response[:match.start()].strip()
            
            # Parse data fields
            data = {}
            data['health_change'] = self._extract_value(data_text, 'HEALTH_CHANGE', int, 0)
            data['gold_change'] = self._extract_value(data_text, 'GOLD_CHANGE', int, 0)
            data['xp_change'] = self._extract_value(data_text, 'XP_CHANGE', int, 0)
            data['items_gained'] = self._extract_list(data_text, 'ITEMS_GAINED')
            data['items_lost'] = self._extract_list(data_text, 'ITEMS_LOST')
            data['location'] = self._extract_value(data_text, 'LOCATION', str, self.game_state.location)
            
            return story_text, data
        
        return response, {}
    
    def _extract_value(self, text: str, key: str, value_type, default):
        """Extract a value from data block"""
        pattern = f'{key}:\\s*(.+?)(?:\\n|$)'
        match = re.search(pattern, text)
        if match:
            try:
                value_str = match.group(1).strip()
                if value_type == int:
                    # Handle negative numbers and clean input
                    value_str = re.sub(r'[^\d\-]', '', value_str)
                    return int(value_str) if value_str and value_str != '-' else default
                return value_type(value_str)
            except:
                return default
        return default
    
    def _extract_list(self, text: str, key: str) -> List[str]:
        """Extract a comma-separated list from data block"""
        pattern = f'{key}:\\s*(.+?)(?:\\n|$)'
        match = re.search(pattern, text)
        if match:
            value = match.group(1).strip()
            if value.lower() == 'none' or not value:
                return []
            return [item.strip() for item in value.split(',') if item.strip()]
        return []
    
    def _apply_game_data(self, data: Dict):
        """Apply parsed game data to game state"""
        if not data:
            return
        
        # Apply health change
        health_change = data.get('health_change', 0)
        if health_change < 0:
            self.game_state.take_damage(abs(health_change))
        elif health_change > 0:
            self.game_state.heal(health_change)
        
        # Apply gold change
        self.game_state.gold += data.get('gold_change', 0)
        self.game_state.gold = max(0, self.game_state.gold)
        
        # Apply experience
        xp = data.get('xp_change', 0)
        if xp > 0:
            self.game_state.add_experience(xp)
        
        # Apply inventory changes
        for item in data.get('items_gained', []):
            if item:
                self.game_state.add_item(item)
        
        for item in data.get('items_lost', []):
            if item:
                self.game_state.remove_item(item)
        
        # Update location
        location = data.get('location')
        if location:
            self.game_state.location = location
