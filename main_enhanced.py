"""
Enhanced AI Dungeon Master - Beautiful GUI with Character Creation
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import threading
from typing import Optional
from game_engine import AIDungeonMaster, DiceRoller, GameState
from save_manager import SaveManager
from config_manager import ConfigManager


class StatusBar(tk.Frame):
    """Visual status bar with color gradient and animations"""
    
    def __init__(self, parent, label: str, max_value: int = 100, color_full: str = "#4CAF50", 
                 color_low: str = "#F44336", height: int = 25, icon: str = ""):
        super().__init__(parent, bg="#2b2b2b")
        
        self.max_value = max_value
        self.current_value = max_value
        self.color_full = color_full
        self.color_low = color_low
        
        # Icon and Label
        label_text = f"{icon} {label}" if icon else label
        self.label = tk.Label(self, text=label_text, bg="#2b2b2b", fg="white", 
                             font=("Arial", 10, "bold"), width=12, anchor="w")
        self.label.pack(side=tk.LEFT, padx=5)
        
        # Bar container with border
        self.bar_container = tk.Frame(self, bg="#1a1a1a", relief=tk.GROOVE, bd=2)
        self.bar_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Canvas for bar
        self.canvas = tk.Canvas(self.bar_container, height=height, bg="#1a1a1a", 
                               highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Value label
        self.value_label = tk.Label(self, text=f"{self.current_value}/{self.max_value}", 
                                    bg="#2b2b2b", fg="white", font=("Arial", 10, "bold"),
                                    width=8)
        self.value_label.pack(side=tk.RIGHT, padx=5)
        
        self.bar_rect = None
        self.update_bar(self.current_value)
    
    def update_bar(self, value: int, max_value: Optional[int] = None):
        """Update bar with new value and animation"""
        if max_value is not None:
            self.max_value = max_value
        
        self.current_value = max(0, min(value, self.max_value))
        percentage = self.current_value / self.max_value if self.max_value > 0 else 0
        
        # Update canvas
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1:
            width = 300
            height = 20
        
        bar_width = int(width * percentage)
        
        # Color gradient based on percentage
        if percentage > 0.6:
            color = self.color_full
        elif percentage > 0.3:
            color = "#FFA726"  # Orange
        else:
            color = self.color_low
        
        # Clear and redraw with gradient effect
        self.canvas.delete("all")
        if bar_width > 0:
            # Add shadow effect
            self.canvas.create_rectangle(2, 2, bar_width + 2, height, fill="#000000", outline="")
            # Main bar
            self.bar_rect = self.canvas.create_rectangle(
                0, 0, bar_width, height - 2, fill=color, outline=""
            )
            # Highlight effect
            if bar_width > 4:
                self.canvas.create_rectangle(
                    2, 2, bar_width - 2, 6, fill="#ffffff", stipple="gray25", outline=""
                )
        
        # Update label with color
        self.value_label.config(
            text=f"{self.current_value}/{self.max_value}",
            fg=color if percentage > 0.3 else self.color_low
        )


class CharacterCreationDialog(tk.Toplevel):
    """Character creation dialog"""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Create Your Character")
        self.geometry("600x700")
        self.configure(bg="#1a1a1a")
        self.resizable(False, False)
        
        self.character_name = "Hero"
        self.character_class = "Adventurer"
        self.result = None
        
        self._create_widgets()
        
        # Center window
        self.transient(parent)
        self.grab_set()
        
    def _create_widgets(self):
        # Title
        title_frame = tk.Frame(self, bg="#2b2b2b", pady=15)
        title_frame.pack(fill=tk.X)
        
        tk.Label(title_frame, text="⚔️ CREATE YOUR HERO ⚔️", 
                bg="#2b2b2b", fg="#FFD700", font=("Arial", 18, "bold")).pack()
        
        # Name entry
        name_frame = tk.Frame(self, bg="#1a1a1a", pady=10)
        name_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(name_frame, text="Hero Name:", bg="#1a1a1a", fg="white", 
                font=("Arial", 12, "bold")).pack(anchor=tk.W, pady=5)
        
        self.name_entry = tk.Entry(name_frame, bg="#2d2d2d", fg="white", 
                                   font=("Arial", 12), relief=tk.FLAT, 
                                   insertbackground="white")
        self.name_entry.insert(0, "Hero")
        self.name_entry.pack(fill=tk.X, ipady=8)
        
        # Class selection
        class_frame = tk.Frame(self, bg="#1a1a1a", pady=10)
        class_frame.pack(fill=tk.BOTH, expand=True, padx=20)
        
        tk.Label(class_frame, text="Choose Your Class:", bg="#1a1a1a", fg="white", 
                font=("Arial", 12, "bold")).pack(anchor=tk.W, pady=5)
        
        self.class_var = tk.StringVar(value="Warrior")
        
        classes = {
            "Warrior": {
                "desc": "Masters of melee combat with high strength and constitution. Excel in direct confrontation.",
                "stats": "STR: 15 | DEX: 10 | INT: 8 | CHA: 10 | CON: 14",
                "skills": "Power Strike, Defensive Stance, Battle Cry",
                "icon": "⚔️"
            },
            "Mage": {
                "desc": "Wielders of arcane magic with devastating spells. High intelligence and mana pool.",
                "stats": "STR: 8 | DEX: 10 | INT: 15 | CHA: 12 | CON: 10",
                "skills": "Fireball, Ice Shield, Detect Magic",
                "icon": "🔮"
            },
            "Rogue": {
                "desc": "Stealthy assassins with quick reflexes. Masters of dexterity and cunning.",
                "stats": "STR: 10 | DEX: 15 | INT: 12 | CHA: 10 | CON: 10",
                "skills": "Sneak Attack, Pick Lock, Dodge",
                "icon": "🗡️"
            },
            "Cleric": {
                "desc": "Divine healers and protectors. Balanced stats with powerful support abilities.",
                "stats": "STR: 10 | DEX: 10 | INT: 12 | CHA: 14 | CON: 12",
                "skills": "Heal, Divine Protection, Turn Undead",
                "icon": "✨"
            },
            "Adventurer": {
                "desc": "Jack of all trades with balanced abilities. Great for beginners!",
                "stats": "STR: 10 | DEX: 10 | INT: 10 | CHA: 10 | CON: 10",
                "skills": "Quick Thinking, Survival Instinct",
                "icon": "🎒"
            }
        }
        
        for class_name, info in classes.items():
            frame = tk.Frame(class_frame, bg="#2d2d2d", relief=tk.RAISED, bd=2)
            frame.pack(fill=tk.X, pady=5)
            
            # Radio button with icon
            rb_frame = tk.Frame(frame, bg="#2d2d2d")
            rb_frame.pack(fill=tk.X, padx=10, pady=5)
            
            rb = tk.Radiobutton(rb_frame, text=f"{info['icon']} {class_name}", 
                               variable=self.class_var, value=class_name,
                               bg="#2d2d2d", fg="#FFD700", selectcolor="#1a1a1a",
                               font=("Arial", 12, "bold"), activebackground="#2d2d2d",
                               activeforeground="#FFD700")
            rb.pack(side=tk.LEFT)
            
            # Description
            desc_frame = tk.Frame(frame, bg="#2d2d2d")
            desc_frame.pack(fill=tk.X, padx=10, pady=5)
            
            tk.Label(desc_frame, text=info['desc'], bg="#2d2d2d", fg="#cccccc", 
                    font=("Arial", 9), wraplength=500, justify=tk.LEFT).pack(anchor=tk.W)
            
            tk.Label(desc_frame, text=f"📊 {info['stats']}", bg="#2d2d2d", fg="#4CAF50", 
                    font=("Arial", 8, "bold")).pack(anchor=tk.W, pady=2)
            
            tk.Label(desc_frame, text=f"🎯 Skills: {info['skills']}", bg="#2d2d2d", fg="#2196F3", 
                    font=("Arial", 8)).pack(anchor=tk.W)
        
        # Buttons
        button_frame = tk.Frame(self, bg="#2b2b2b", pady=15)
        button_frame.pack(fill=tk.X)
        
        tk.Button(button_frame, text="Start Adventure!", command=self._on_start,
                 bg="#4CAF50", fg="white", font=("Arial", 14, "bold"),
                 relief=tk.FLAT, padx=30, pady=10, cursor="hand2").pack(side=tk.LEFT, padx=20)
        
        tk.Button(button_frame, text="Cancel", command=self._on_cancel,
                 bg="#F44336", fg="white", font=("Arial", 14, "bold"),
                 relief=tk.FLAT, padx=30, pady=10, cursor="hand2").pack(side=tk.RIGHT, padx=20)
    
    def _on_start(self):
        self.character_name = self.name_entry.get().strip() or "Hero"
        self.character_class = self.class_var.get()
        self.result = (self.character_name, self.character_class)
        self.destroy()
    
    def _on_cancel(self):
        self.result = None
        self.destroy()


class RPGGameGUI:
    """Enhanced main GUI application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎭 AI Dungeon Master - Epic RPG Adventure")
        self.root.geometry("1400x900")
        self.root.configure(bg="#0a0a0a")
        
        # Game components
        self.game_engine: Optional[AIDungeonMaster] = None
        self.save_manager = SaveManager()
        self.config_manager = ConfigManager()
        self.api_key = self.config_manager.get_api_key()
        self.game_active = False
        
        # Create UI
        self._create_menu()
        self._create_main_layout()
        
        # Show welcome screen
        self._show_welcome()
    
    def _create_menu(self):
        """Create enhanced menu bar"""
        menubar = tk.Menu(self.root, bg="#2b2b2b", fg="white")
        self.root.config(menu=menubar)
        
        # Game menu
        game_menu = tk.Menu(menubar, tearoff=0, bg="#2b2b2b", fg="white")
        menubar.add_cascade(label="🎮 Game", menu=game_menu)
        game_menu.add_command(label="⚔️  New Adventure", command=self._new_game)
        game_menu.add_command(label="💾 Save Game", command=self._save_game)
        game_menu.add_command(label="📂 Load Game", command=self._load_game)
        game_menu.add_separator()
        game_menu.add_command(label="🔑 Configure API Key", command=self._configure_api)
        game_menu.add_separator()
        game_menu.add_command(label="🚪 Exit", command=self.root.quit)
        
        # Character menu
        char_menu = tk.Menu(menubar, tearoff=0, bg="#2b2b2b", fg="white")
        menubar.add_cascade(label="👤 Character", menu=char_menu)
        char_menu.add_command(label="📊 View Stats", command=self._show_stats)
        char_menu.add_command(label="🎒 Inventory", command=self._show_inventory)
        char_menu.add_command(label="🎯 Skills", command=self._show_skills)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg="#2b2b2b", fg="white")
        menubar.add_cascade(label="❓ Help", menu=help_menu)
        help_menu.add_command(label="📖 How to Play", command=self._show_help)
        help_menu.add_command(label="ℹ️  About", command=self._show_about)
    
    def _create_main_layout(self):
        """Create enhanced main UI layout"""
        # Top banner
        banner = tk.Frame(self.root, bg="#1a1a1a", height=60)
        banner.pack(fill=tk.X)
        banner.pack_propagate(False)
        
        tk.Label(banner, text="🎭 AI DUNGEON MASTER 🎭", bg="#1a1a1a", 
                fg="#FFD700", font=("Arial", 24, "bold")).pack(pady=10)
        
        # Status bars frame
        self.status_frame = tk.Frame(self.root, bg="#2b2b2b", pady=10)
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Character info
        char_info_frame = tk.Frame(self.status_frame, bg="#2b2b2b")
        char_info_frame.pack(fill=tk.X, pady=5)
        
        self.char_name_label = tk.Label(char_info_frame, text="Character: Hero", 
                                        bg="#2b2b2b", fg="#FFD700", font=("Arial", 14, "bold"))
        self.char_name_label.pack(side=tk.LEFT, padx=10)
        
        self.char_class_label = tk.Label(char_info_frame, text="Class: Adventurer", 
                                         bg="#2b2b2b", fg="#4CAF50", font=("Arial", 12))
        self.char_class_label.pack(side=tk.LEFT, padx=10)
        
        # Health bar
        self.health_bar = StatusBar(self.status_frame, "Health", 100, "#4CAF50", "#F44336", 30, "❤️")
        self.health_bar.pack(fill=tk.X, pady=2)
        
        # Mana bar
        self.mana_bar = StatusBar(self.status_frame, "Mana", 50, "#2196F3", "#1565C0", 25, "💧")
        self.mana_bar.pack(fill=tk.X, pady=2)
        
        # Experience bar
        self.xp_bar = StatusBar(self.status_frame, "Experience", 100, "#FFD700", "#FFA726", 25, "⭐")
        self.xp_bar.pack(fill=tk.X, pady=2)
        
        # Stats panel
        stats_frame = tk.Frame(self.status_frame, bg="#2b2b2b")
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.level_label = tk.Label(stats_frame, text="⚔️ Level: 1", bg="#2b2b2b", 
                                    fg="white", font=("Arial", 12, "bold"))
        self.level_label.pack(side=tk.LEFT, padx=10)
        
        self.gold_label = tk.Label(stats_frame, text="💰 Gold: 0", bg="#2b2b2b", 
                                   fg="#FFD700", font=("Arial", 12, "bold"))
        self.gold_label.pack(side=tk.LEFT, padx=10)
        
        self.location_label = tk.Label(stats_frame, text="📍 Unknown Location", 
                                      bg="#2b2b2b", fg="#4CAF50", font=("Arial", 12))
        self.location_label.pack(side=tk.LEFT, padx=10)
        
        self.kills_label = tk.Label(stats_frame, text="💀 Kills: 0", 
                                    bg="#2b2b2b", fg="#F44336", font=("Arial", 12))
        self.kills_label.pack(side=tk.LEFT, padx=10)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg="#0a0a0a")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left side - Story text
        story_container = tk.Frame(content_frame, bg="#1a1a1a", relief=tk.RAISED, bd=2)
        story_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        story_header = tk.Frame(story_container, bg="#2b2b2b")
        story_header.pack(fill=tk.X)
        
        tk.Label(story_header, text="📜 Adventure Log", bg="#2b2b2b", 
                fg="#FFD700", font=("Arial", 14, "bold")).pack(side=tk.LEFT, padx=10, pady=5)
        
        self.story_text = scrolledtext.ScrolledText(
            story_container, wrap=tk.WORD, bg="#1a1a1a", fg="#e0e0e0",
            font=("Georgia", 12), relief=tk.FLAT, padx=15, pady=15
        )
        self.story_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        self.story_text.config(state=tk.DISABLED)
        
        # Right side - Inventory and Skills
        right_panel = tk.Frame(content_frame, bg="#0a0a0a", width=300)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH)
        right_panel.pack_propagate(False)
        
        # Inventory
        inventory_container = tk.Frame(right_panel, bg="#1a1a1a", relief=tk.RAISED, bd=2)
        inventory_container.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        inv_header = tk.Frame(inventory_container, bg="#2b2b2b")
        inv_header.pack(fill=tk.X)
        
        tk.Label(inv_header, text="🎒 Inventory", bg="#2b2b2b", 
                fg="#FFD700", font=("Arial", 12, "bold")).pack(padx=10, pady=5)
        
        self.inventory_listbox = tk.Listbox(
            inventory_container, bg="#1a1a1a", fg="#4CAF50", 
            font=("Arial", 10), relief=tk.FLAT, selectmode=tk.SINGLE,
            selectbackground="#2b2b2b", selectforeground="#FFD700"
        )
        self.inventory_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Skills
        skills_container = tk.Frame(right_panel, bg="#1a1a1a", relief=tk.RAISED, bd=2)
        skills_container.pack(fill=tk.BOTH, expand=True)
        
        skills_header = tk.Frame(skills_container, bg="#2b2b2b")
        skills_header.pack(fill=tk.X)
        
        tk.Label(skills_header, text="🎯 Skills", bg="#2b2b2b", 
                fg="#FFD700", font=("Arial", 12, "bold")).pack(padx=10, pady=5)
        
        self.skills_listbox = tk.Listbox(
            skills_container, bg="#1a1a1a", fg="#2196F3", 
            font=("Arial", 10), relief=tk.FLAT, selectmode=tk.SINGLE,
            selectbackground="#2b2b2b", selectforeground="#FFD700"
        )
        self.skills_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Bottom frame - Input area
        input_frame = tk.Frame(self.root, bg="#2b2b2b", relief=tk.RAISED, bd=2)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(input_frame, text="⚔️  Your Action:", bg="#2b2b2b", 
                fg="#FFD700", font=("Arial", 12, "bold")).pack(anchor=tk.W, padx=10, pady=5)
        
        # Action entry and buttons
        action_container = tk.Frame(input_frame, bg="#2b2b2b")
        action_container.pack(fill=tk.X, padx=10, pady=10)
        
        self.action_entry = tk.Entry(
            action_container, bg="#1a1a1a", fg="white", 
            font=("Arial", 13), relief=tk.GROOVE, insertbackground="white", bd=2
        )
        self.action_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=10, padx=(0, 5))
        self.action_entry.bind('<Return>', lambda e: self._submit_action())
        
        self.submit_btn = tk.Button(
            action_container, text="✅ Submit", command=self._submit_action,
            bg="#4CAF50", fg="white", font=("Arial", 12, "bold"),
            relief=tk.RAISED, padx=20, cursor="hand2", bd=2
        )
        self.submit_btn.pack(side=tk.LEFT, padx=2)
        
        self.dice_btn = tk.Button(
            action_container, text="🎲 Roll Dice", command=self._skill_check_action,
            bg="#FF9800", fg="white", font=("Arial", 12, "bold"),
            relief=tk.RAISED, padx=20, cursor="hand2", bd=2
        )
        self.dice_btn.pack(side=tk.LEFT, padx=2)
        
        # Disable input initially
        self._set_input_enabled(False)
    
    def _set_input_enabled(self, enabled: bool):
        """Enable or disable input controls"""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.action_entry.config(state=state)
        self.submit_btn.config(state=state)
        self.dice_btn.config(state=state)
    
    def _append_story(self, text: str, tag: str = "normal"):
        """Append text to story display with enhanced formatting"""
        self.story_text.config(state=tk.NORMAL)
        
        # Configure tags for different text styles
        self.story_text.tag_config("normal", foreground="#e0e0e0", spacing1=5)
        self.story_text.tag_config("player", foreground="#4CAF50", font=("Georgia", 12, "bold"), spacing1=10)
        self.story_text.tag_config("dice", foreground="#FF9800", font=("Georgia", 12, "bold"), spacing1=5)
        self.story_text.tag_config("system", foreground="#2196F3", font=("Georgia", 11, "italic"), spacing1=5)
        self.story_text.tag_config("critical", foreground="#F44336", font=("Georgia", 12, "bold"), spacing1=5)
        self.story_text.tag_config("success", foreground="#4CAF50", font=("Georgia", 12, "bold"), spacing1=5)
        
        self.story_text.insert(tk.END, text + "\n\n", tag)
        self.story_text.see(tk.END)
        self.story_text.config(state=tk.DISABLED)
    
    def _update_stats(self):
        """Update all status displays with enhanced visuals"""
        if not self.game_engine:
            return
        
        state = self.game_engine.game_state
        
        # Update character info
        self.char_name_label.config(text=f"⚔️ {state.character_name}")
        self.char_class_label.config(text=f"Class: {state.character_class}")
        
        # Update status bars with animations
        self.health_bar.update_bar(state.health, state.max_health)
        self.mana_bar.update_bar(state.mana, state.max_mana)
        
        # XP progress within current level
        xp_in_level = state.experience % 100
        self.xp_bar.update_bar(xp_in_level, 100)
        
        # Update labels
        self.level_label.config(text=f"⚔️ Level: {state.level}")
        self.gold_label.config(text=f"💰 Gold: {state.gold}")
        self.location_label.config(text=f"📍 {state.location}")
        self.kills_label.config(text=f"💀 Kills: {state.kills}")
        
        # Update inventory with icons
        self.inventory_listbox.delete(0, tk.END)
        for item in state.inventory:
            self.inventory_listbox.insert(tk.END, f"  ⚡ {item}")
        
        # Update skills
        self.skills_listbox.delete(0, tk.END)
        for skill in state.skills:
            self.skills_listbox.insert(tk.END, f"  🎯 {skill}")
    
    def _show_welcome(self):
        """Show enhanced welcome message"""
        welcome = """
╔══════════════════════════════════════════════════════════╗
║          🎭 WELCOME TO AI DUNGEON MASTER 🎭             ║
║                  EPIC RPG ADVENTURE                      ║
╚══════════════════════════════════════════════════════════╝

An AI-powered text RPG with REAL dice mechanics and character classes!

✨ NEW FEATURES:
   🎯 5 Unique Character Classes (Warrior, Mage, Rogue, Cleric, Adventurer)
   📊 Advanced Stats & Skills System
   💧 Mana & Stamina Management
   🎲 Enhanced Dice Rolling
   💾 Auto-save After Every Action
   🏆 Achievement Tracking

⚔️  TO BEGIN YOUR LEGENDARY ADVENTURE:
   1. Game → Configure API Key (if not set)
   2. Game → New Adventure
   3. Create Your Hero!

May fortune smile upon your journey, brave adventurer!
The realm awaits your legend... ⚔️✨
"""
        self._append_story(welcome, "system")
    
    def _configure_api(self):
        """Configure Gemini API key"""
        current = "✅ API key is saved" if self.api_key else "❌ No API key configured"
        
        key = simpledialog.askstring(
            "API Key Configuration",
            f"Enter your Google Gemini API key:\n\n{current}\n\nGet free API key at:\nhttps://makersuite.google.com/app/apikey\n\n(Saved to ~/.ai_dungeon_master/config.json)",
            parent=self.root
        )
        
        if key:
            self.api_key = key.strip()
            if self.config_manager.set_api_key(self.api_key):
                messagebox.showinfo("Success", "✅ API key configured and saved!\n\nYou won't need to enter it again.")
            else:
                messagebox.showwarning("Warning", "⚠️  API key set for this session, but couldn't save to disk.")
    
    def _new_game(self):
        """Start a new game with character creation"""
        if not self.api_key:
            messagebox.showerror("Error", "⚠️  Please configure your API key first!\n\nGo to Game → Configure API Key")
            return
        
        if self.game_active:
            if not messagebox.askyesno("Confirm", "Start a new adventure? Current progress will be lost unless saved."):
                return
        
        # Show character creation dialog
        dialog = CharacterCreationDialog(self.root)
        self.root.wait_window(dialog)
        
        if not dialog.result:
            return  # User cancelled
        
        character_name, character_class = dialog.result
        
        try:
            # Create new game engine
            self.game_engine = AIDungeonMaster(self.api_key)
            
            # Clear display
            self.story_text.config(state=tk.NORMAL)
            self.story_text.delete(1.0, tk.END)
            self.story_text.config(state=tk.DISABLED)
            
            self._append_story(f"=== STARTING NEW ADVENTURE ===\nCreating {character_name} the {character_class}...\n", "system")
            self._set_input_enabled(False)
            self.submit_btn.config(text="Loading...")
            
            # Start game in background thread
            threading.Thread(target=self._start_game_thread, args=(character_class, character_name), daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"❌ Failed to start game:\n{str(e)}")
    
    def _start_game_thread(self, character_class, character_name):
        """Background thread for starting game"""
        try:
            story = self.game_engine.start_new_game(character_class, character_name)
            
            # Update UI in main thread
            self.root.after(0, lambda: self._game_started(story))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"❌ AI Error:\n{str(e)}"))
            self.root.after(0, lambda: self._set_input_enabled(True))
    
    def _game_started(self, story: str):
        """Called when game successfully starts"""
        self.game_active = True
        self._append_story(story, "normal")
        self._update_stats()
        self._set_input_enabled(True)
        self.submit_btn.config(text="✅ Submit")
        self.action_entry.focus()
    
    def _submit_action(self):
        """Submit player action without dice roll"""
        action = self.action_entry.get().strip()
        if not action or not self.game_active:
            return
        
        self._process_action(action, None)
    
    def _skill_check_action(self):
        """Submit player action with skill check"""
        action = self.action_entry.get().strip()
        if not action or not self.game_active:
            return
        
        # Ask for difficulty
        difficulty = simpledialog.askinteger(
            "🎲 Skill Check",
            "Choose difficulty level:\n\n5 = Very Easy\n10 = Easy\n15 = Medium (Recommended)\n20 = Hard\n25 = Very Hard\n30 = Nearly Impossible",
            initialvalue=15,
            minvalue=1,
            maxvalue=30,
            parent=self.root
        )
        
        if difficulty is None:
            return
        
        # Roll dice
        dice_roller = DiceRoller()
        success, roll, desc = dice_roller.skill_check(difficulty)
        
        # Show roll result with enhanced formatting
        roll_text = f"🎲 SKILL CHECK (DC {difficulty})\nRolled: {roll} - {desc}"
        self._append_story(roll_text, "success" if success else "critical")
        
        self._process_action(action, (success, roll, desc))
    
    def _process_action(self, action: str, skill_check):
        """Process action in background"""
        self._append_story(f"⚔️  {self.game_engine.game_state.character_name}: {action}", "player")
        self.action_entry.delete(0, tk.END)
        self._set_input_enabled(False)
        self.submit_btn.config(text="⏳ AI Thinking...")
        
        # Process in background
        threading.Thread(
            target=self._process_action_thread,
            args=(action, skill_check),
            daemon=True
        ).start()
    
    def _process_action_thread(self, action: str, skill_check):
        """Background thread for processing action"""
        try:
            response = self.game_engine.process_action(action, skill_check)
            
            # Check if player died
            if not self.game_engine.game_state.is_alive():
                self.root.after(0, lambda: self._game_over(response))
            else:
                self.root.after(0, lambda: self._action_processed(response))
                
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"❌ AI Error:\n{str(e)}"))
            self.root.after(0, lambda: self._set_input_enabled(True))
    
    def _action_processed(self, response: str):
        """Called when action is processed"""
        self._append_story(response, "normal")
        self._update_stats()
        self._set_input_enabled(True)
        self.submit_btn.config(text="✅ Submit")
        self.action_entry.focus()
        
        # Auto-save
        self.save_manager.auto_save(self.game_engine.game_state)
    
    def _game_over(self, final_story: str):
        """Handle game over"""
        self._append_story(final_story, "normal")
        self._append_story("\n💀 GAME OVER 💀\n\nYour adventure has ended...\nBut legends never truly die!", "critical")
        self._update_stats()
        self.game_active = False
        
        if messagebox.askyesno("Game Over", "💀 Your character has fallen!\n\nStart a new adventure?"):
            self._new_game()
    
    def _save_game(self):
        """Save current game"""
        if not self.game_active or not self.game_engine:
            messagebox.showwarning("Warning", "⚠️  No active game to save!")
            return
        
        state = self.game_engine.game_state
        default_name = f"{state.character_name}_{state.character_class}_Lv{state.level}"
        
        slot_name = simpledialog.askstring(
            "💾 Save Game",
            "Enter a name for this save:",
            initialvalue=default_name,
            parent=self.root
        )
        
        if slot_name:
            if self.save_manager.save_game(state, slot_name):
                messagebox.showinfo("Success", f"✅ Game saved as '{slot_name}'!")
            else:
                messagebox.showerror("Error", "❌ Failed to save game!")
    
    def _load_game(self):
        """Load a saved game"""
        if not self.api_key:
            messagebox.showerror("Error", "⚠️  Please configure your API key first!")
            return
        
        saves = self.save_manager.list_saves()
        
        if not saves:
            messagebox.showinfo("No Saves", "📂 No saved games found.")
            return
        
        # Create enhanced selection dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("📂 Load Game")
        dialog.geometry("600x500")
        dialog.configure(bg="#1a1a1a")
        
        tk.Label(dialog, text="Select a save to load:", bg="#1a1a1a", 
                fg="#FFD700", font=("Arial", 14, "bold")).pack(pady=10)
        
        listbox = tk.Listbox(dialog, bg="#2d2d2d", fg="white", font=("Arial", 10),
                            selectbackground="#4CAF50", selectforeground="white")
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for save in saves:
            text = f"📜 {save['slot_name']} | Lvl {save['level']} | {save['location']} | {save['timestamp'][:19]}"
            listbox.insert(tk.END, text)
        
        def load_selected():
            selection = listbox.curselection()
            if selection:
                save = saves[selection[0]]
                dialog.destroy()
                self._do_load_game(save['slot_name'])
        
        btn_frame = tk.Frame(dialog, bg="#1a1a1a")
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="✅ Load", command=load_selected, bg="#4CAF50", 
                 fg="white", font=("Arial", 12, "bold"), padx=20).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="❌ Cancel", command=dialog.destroy, bg="#F44336", 
                 fg="white", font=("Arial", 12, "bold"), padx=20).pack(side=tk.LEFT, padx=5)
    
    def _do_load_game(self, slot_name: str):
        """Actually load the game"""
        try:
            save_data = self.save_manager.load_game(slot_name)
            if not save_data:
                messagebox.showerror("Error", "❌ Failed to load save!")
                return
            
            self.game_engine = AIDungeonMaster(self.api_key)
            self.game_engine.game_state.from_dict(save_data['game_state'])
            
            if self.game_engine.game_state.chat_history:
                self.game_engine.chat = self.game_engine.model.start_chat(history=[])
            
            # Update UI
            self.story_text.config(state=tk.NORMAL)
            self.story_text.delete(1.0, tk.END)
            self.story_text.config(state=tk.DISABLED)
            
            self._append_story(f"=== GAME LOADED: {slot_name} ===\n", "system")
            self._append_story(f"Welcome back, {self.game_engine.game_state.character_name} the {self.game_engine.game_state.character_class}!\nYour adventure continues...\n", "success")
            
            self.game_active = True
            self._update_stats()
            self._set_input_enabled(True)
            self.action_entry.focus()
            
            messagebox.showinfo("Success", "✅ Game loaded successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"❌ Failed to load game:\n{str(e)}")
    
    def _show_stats(self):
        """Show detailed character stats"""
        if not self.game_engine:
            messagebox.showinfo("No Character", "⚠️  No active character!")
            return
        
        state = self.game_engine.game_state
        stats_text = f"""
📊 CHARACTER STATS

⚔️  Name: {state.character_name}
🎭 Class: {state.character_class}
⭐ Level: {state.level}

❤️  Health: {state.health}/{state.max_health}
💧 Mana: {state.mana}/{state.max_mana}
💨 Stamina: {state.stamina}/{state.max_stamina}

📊 ATTRIBUTES:
   STR: {state.stats.get('strength', 10)}
   DEX: {state.stats.get('dexterity', 10)}
   INT: {state.stats.get('intelligence', 10)}
   CHA: {state.stats.get('charisma', 10)}
   CON: {state.stats.get('constitution', 10)}

💰 Gold: {state.gold}
⭐ XP: {state.experience}
💀 Kills: {state.kills}
"""
        messagebox.showinfo("Character Stats", stats_text)
    
    def _show_inventory(self):
        """Show detailed inventory"""
        if not self.game_engine:
            messagebox.showinfo("No Character", "⚠️  No active character!")
            return
        
        state = self.game_engine.game_state
        inv_text = f"🎒 INVENTORY\n\n"
        if state.inventory:
            for i, item in enumerate(state.inventory, 1):
                inv_text += f"{i}. {item}\n"
        else:
            inv_text += "Empty"
        
        messagebox.showinfo("Inventory", inv_text)
    
    def _show_skills(self):
        """Show character skills"""
        if not self.game_engine:
            messagebox.showinfo("No Character", "⚠️  No active character!")
            return
        
        state = self.game_engine.game_state
        skills_text = f"🎯 SKILLS\n\n"
        if state.skills:
            for i, skill in enumerate(state.skills, 1):
                skills_text += f"{i}. {skill}\n"
        else:
            skills_text += "No skills learned"
        
        messagebox.showinfo("Skills", skills_text)
    
    def _show_help(self):
        """Show enhanced help dialog"""
        help_text = """
🎮 HOW TO PLAY

1. CHARACTER CREATION
   Choose from 5 unique classes, each with special abilities!

2. ACTIONS
   Type what you want to do and press Enter or Submit

3. DICE ROLLS 🎲
   Click "Roll Dice" for skill checks
   Choose difficulty: 5 (Easy) to 30 (Impossible)

4. GAME MECHANICS
   • Health/Mana/XP auto-update
   • Level up every 100 XP
   • Use class-specific skills
   • Collect items and gold

5. SAVING
   • Auto-saves after each action
   • Manual save: Game → Save Game
   • Load anytime: Game → Load Game

💡 TIPS:
   • Be creative and descriptive!
   • Use your class abilities strategically
   • Save before risky decisions
   • Explore everywhere!
"""
        messagebox.showinfo("How to Play", help_text)
    
    def _show_about(self):
        """Show about dialog"""
        about_text = """
🎭 AI Dungeon Master v2.0
EPIC RPG ADVENTURE

Created with:
• Python & tkinter
• Google Gemini AI 2.5
• Love for classic RPGs

✨ FEATURES:
• 5 Character Classes
• Real d20 Dice System
• Advanced Stats & Skills
• Save/Load System
• Visual Status Bars
• Infinite Replayability

Every adventure is unique!
Your legend awaits... ⚔️✨
"""
        messagebox.showinfo("About", about_text)


def main():
    """Main entry point"""
    root = tk.Tk()
    app = RPGGameGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
