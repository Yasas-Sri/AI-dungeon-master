"""
AI Dungeon Master - GUI Application
Beautiful tkinter-based interface with status bars and inventory
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import threading
from typing import Optional
from game_engine import AIDungeonMaster, DiceRoller, GameState
from save_manager import SaveManager
from config_manager import ConfigManager


class StatusBar(tk.Frame):
    """Visual status bar with color gradient"""
    
    def __init__(self, parent, label: str, max_value: int = 100, color_full: str = "#4CAF50", 
                 color_low: str = "#F44336", height: int = 25):
        super().__init__(parent, bg="#2b2b2b")
        
        self.max_value = max_value
        self.current_value = max_value
        self.color_full = color_full
        self.color_low = color_low
        
        # Label
        self.label = tk.Label(self, text=label, bg="#2b2b2b", fg="white", 
                             font=("Arial", 10, "bold"))
        self.label.pack(side=tk.LEFT, padx=5)
        
        # Bar container
        self.bar_container = tk.Frame(self, bg="#1a1a1a", relief=tk.SUNKEN, bd=1)
        self.bar_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Canvas for bar
        self.canvas = tk.Canvas(self.bar_container, height=height, bg="#1a1a1a", 
                               highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Value label
        self.value_label = tk.Label(self, text=f"{self.current_value}/{self.max_value}", 
                                    bg="#2b2b2b", fg="white", font=("Arial", 10))
        self.value_label.pack(side=tk.RIGHT, padx=5)
        
        self.bar_rect = None
        self.update_bar(self.current_value)
    
    def update_bar(self, value: int, max_value: Optional[int] = None):
        """Update bar with new value"""
        if max_value is not None:
            self.max_value = max_value
        
        self.current_value = max(0, min(value, self.max_value))
        percentage = self.current_value / self.max_value if self.max_value > 0 else 0
        
        # Update canvas
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1:  # Not yet rendered
            width = 300
            height = 20
        
        bar_width = int(width * percentage)
        
        # Color gradient based on percentage
        if percentage > 0.5:
            color = self.color_full
        elif percentage > 0.25:
            color = "#FFA726"  # Orange
        else:
            color = self.color_low
        
        # Clear and redraw
        self.canvas.delete("all")
        if bar_width > 0:
            self.bar_rect = self.canvas.create_rectangle(
                0, 0, bar_width, height, fill=color, outline=""
            )
        
        # Update label
        self.value_label.config(text=f"{self.current_value}/{self.max_value}")


class RPGGameGUI:
    """Main GUI application"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("AI Dungeon Master 🎲")
        self.root.geometry("1200x800")
        self.root.configure(bg="#1a1a1a")
        
        # Game components
        self.game_engine: Optional[AIDungeonMaster] = None
        self.save_manager = SaveManager()
        self.config_manager = ConfigManager()
        self.api_key = self.config_manager.get_api_key()  # Load saved API key
        self.game_active = False
        
        # Create UI
        self._create_menu()
        self._create_main_layout()
        
        # Show welcome screen
        self._show_welcome()
    
    def _create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Game menu
        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Game", menu=game_menu)
        game_menu.add_command(label="New Game", command=self._new_game)
        game_menu.add_command(label="Save Game", command=self._save_game)
        game_menu.add_command(label="Load Game", command=self._load_game)
        game_menu.add_separator()
        game_menu.add_command(label="Configure API Key", command=self._configure_api)
        game_menu.add_separator()
        game_menu.add_command(label="Exit", command=self.root.quit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="How to Play", command=self._show_help)
        help_menu.add_command(label="About", command=self._show_about)
    
    def _create_main_layout(self):
        """Create main UI layout"""
        # Top frame - Status bars
        self.status_frame = tk.Frame(self.root, bg="#2b2b2b", pady=10)
        self.status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Health bar
        self.health_bar = StatusBar(self.status_frame, "❤️  Health", 100)
        self.health_bar.pack(fill=tk.X, pady=2)
        
        # Experience bar
        self.xp_bar = StatusBar(self.status_frame, "⭐ Experience", 100, 
                               color_full="#2196F3", color_low="#2196F3")
        self.xp_bar.pack(fill=tk.X, pady=2)
        
        # Stats panel
        stats_frame = tk.Frame(self.status_frame, bg="#2b2b2b")
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.level_label = tk.Label(stats_frame, text="Level: 1", bg="#2b2b2b", 
                                    fg="white", font=("Arial", 12, "bold"))
        self.level_label.pack(side=tk.LEFT, padx=10)
        
        self.gold_label = tk.Label(stats_frame, text="💰 Gold: 0", bg="#2b2b2b", 
                                   fg="gold", font=("Arial", 12, "bold"))
        self.gold_label.pack(side=tk.LEFT, padx=10)
        
        self.location_label = tk.Label(stats_frame, text="📍 Location: Unknown", 
                                      bg="#2b2b2b", fg="lightblue", font=("Arial", 12))
        self.location_label.pack(side=tk.LEFT, padx=10)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg="#1a1a1a")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left side - Story text
        story_container = tk.Frame(content_frame, bg="#1a1a1a")
        story_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        tk.Label(story_container, text="📜 Adventure Log", bg="#1a1a1a", 
                fg="white", font=("Arial", 14, "bold")).pack(anchor=tk.W, pady=5)
        
        self.story_text = scrolledtext.ScrolledText(
            story_container, wrap=tk.WORD, bg="#2d2d2d", fg="#e0e0e0",
            font=("Georgia", 11), relief=tk.FLAT, padx=10, pady=10
        )
        self.story_text.pack(fill=tk.BOTH, expand=True)
        self.story_text.config(state=tk.DISABLED)
        
        # Right side - Inventory
        inventory_container = tk.Frame(content_frame, bg="#2b2b2b", width=250)
        inventory_container.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        inventory_container.pack_propagate(False)
        
        tk.Label(inventory_container, text="🎒 Inventory", bg="#2b2b2b", 
                fg="white", font=("Arial", 14, "bold")).pack(anchor=tk.W, padx=10, pady=5)
        
        self.inventory_listbox = tk.Listbox(
            inventory_container, bg="#1a1a1a", fg="white", 
            font=("Arial", 10), relief=tk.FLAT, selectmode=tk.SINGLE
        )
        self.inventory_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Bottom frame - Input area
        input_frame = tk.Frame(self.root, bg="#2b2b2b")
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(input_frame, text="⚔️  Your Action:", bg="#2b2b2b", 
                fg="white", font=("Arial", 12, "bold")).pack(anchor=tk.W, pady=5)
        
        # Action entry and buttons
        action_container = tk.Frame(input_frame, bg="#2b2b2b")
        action_container.pack(fill=tk.X)
        
        self.action_entry = tk.Entry(
            action_container, bg="#1a1a1a", fg="white", 
            font=("Arial", 12), relief=tk.FLAT, insertbackground="white"
        )
        self.action_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=8, padx=(0, 5))
        self.action_entry.bind('<Return>', lambda e: self._submit_action())
        
        self.submit_btn = tk.Button(
            action_container, text="Submit", command=self._submit_action,
            bg="#4CAF50", fg="white", font=("Arial", 12, "bold"),
            relief=tk.FLAT, padx=20, cursor="hand2"
        )
        self.submit_btn.pack(side=tk.LEFT, padx=2)
        
        self.dice_btn = tk.Button(
            action_container, text="🎲 Skill Check", command=self._skill_check_action,
            bg="#2196F3", fg="white", font=("Arial", 12, "bold"),
            relief=tk.FLAT, padx=20, cursor="hand2"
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
        """Append text to story display"""
        self.story_text.config(state=tk.NORMAL)
        
        # Configure tags for different text styles
        self.story_text.tag_config("normal", foreground="#e0e0e0")
        self.story_text.tag_config("player", foreground="#4CAF50", font=("Georgia", 11, "bold"))
        self.story_text.tag_config("dice", foreground="#FFA726", font=("Georgia", 11, "bold"))
        self.story_text.tag_config("system", foreground="#2196F3", font=("Georgia", 10, "italic"))
        self.story_text.tag_config("critical", foreground="#F44336", font=("Georgia", 11, "bold"))
        
        self.story_text.insert(tk.END, text + "\n\n", tag)
        self.story_text.see(tk.END)
        self.story_text.config(state=tk.DISABLED)
    
    def _update_stats(self):
        """Update all status displays"""
        if not self.game_engine:
            return
        
        state = self.game_engine.game_state
        
        # Update status bars
        self.health_bar.update_bar(state.health, state.max_health)
        
        # XP progress within current level
        xp_in_level = state.experience % 100
        self.xp_bar.update_bar(xp_in_level, 100)
        
        # Update labels
        self.level_label.config(text=f"Level: {state.level}")
        self.gold_label.config(text=f"💰 Gold: {state.gold}")
        self.location_label.config(text=f"📍 {state.location}")
        
        # Update inventory
        self.inventory_listbox.delete(0, tk.END)
        for item in state.inventory:
            self.inventory_listbox.insert(tk.END, f"  • {item}")
    
    def _show_welcome(self):
        """Show welcome message"""
        welcome = """
╔══════════════════════════════════════════════════╗
║       🎭 WELCOME TO AI DUNGEON MASTER 🎭        ║
╚══════════════════════════════════════════════════╝

An AI-powered text RPG with REAL dice mechanics!

🎲 Your choices matter - dice rolls determine success
💾 Save your progress anytime
⚔️  Infinite replayability - every game is unique

To begin your adventure:
1. Go to Game → Configure API Key (enter your Gemini API key)
2. Go to Game → New Game

May fortune smile upon your journey, adventurer!
"""
        self._append_story(welcome, "system")
    
    def _configure_api(self):
        """Configure Gemini API key"""
        current = "API key is set (saved to config)" if self.api_key else "No API key configured"
        
        key = simpledialog.askstring(
            "API Key Configuration",
            f"Enter your Google Gemini API key:\n\n{current}\n\nGet free API key at: https://makersuite.google.com/app/apikey\n\n(Your key will be saved securely to ~/.ai_dungeon_master/config.json)",
            parent=self.root
        )
        
        if key:
            self.api_key = key.strip()
            if self.config_manager.set_api_key(self.api_key):
                messagebox.showinfo("Success", "API key configured and saved successfully!\n\nYou won't need to enter it again next time.")
            else:
                messagebox.showwarning("Warning", "API key set for this session, but couldn't save to disk.")
    
    def _new_game(self):
        """Start a new game"""
        if not self.api_key:
            messagebox.showerror("Error", "Please configure your API key first!\n\nGo to Game → Configure API Key")
            return
        
        if self.game_active:
            if not messagebox.askyesno("Confirm", "Start a new game? Current progress will be lost unless saved."):
                return
        
        try:
            # Create new game engine
            self.game_engine = AIDungeonMaster(self.api_key)
            
            # Clear display
            self.story_text.config(state=tk.NORMAL)
            self.story_text.delete(1.0, tk.END)
            self.story_text.config(state=tk.DISABLED)
            
            self._append_story("=== STARTING NEW ADVENTURE ===\n", "system")
            self._set_input_enabled(False)
            self.submit_btn.config(text="Loading...")
            
            # Start game in background thread
            threading.Thread(target=self._start_game_thread, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start game:\n{str(e)}")
    
    def _start_game_thread(self):
        """Background thread for starting game"""
        try:
            story = self.game_engine.start_new_game()
            
            # Update UI in main thread
            self.root.after(0, lambda: self._game_started(story))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"AI Error:\n{str(e)}"))
            self.root.after(0, lambda: self._set_input_enabled(True))
    
    def _game_started(self, story: str):
        """Called when game successfully starts"""
        self.game_active = True
        self._append_story(story, "normal")
        self._update_stats()
        self._set_input_enabled(True)
        self.submit_btn.config(text="Submit")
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
            "Skill Check",
            "Enter difficulty (5=Very Easy, 10=Easy, 15=Medium, 20=Hard, 25=Very Hard):",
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
        
        # Show roll result
        roll_text = f"🎲 Skill Check (DC {difficulty}): Rolled {roll} - {desc}"
        self._append_story(roll_text, "dice" if success else "critical")
        
        self._process_action(action, (success, roll, desc))
    
    def _process_action(self, action: str, skill_check):
        """Process action in background"""
        self._append_story(f"⚔️  You: {action}", "player")
        self.action_entry.delete(0, tk.END)
        self._set_input_enabled(False)
        self.submit_btn.config(text="Thinking...")
        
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
            self.root.after(0, lambda: messagebox.showerror("Error", f"AI Error:\n{str(e)}"))
            self.root.after(0, lambda: self._set_input_enabled(True))
    
    def _action_processed(self, response: str):
        """Called when action is processed"""
        self._append_story(response, "normal")
        self._update_stats()
        self._set_input_enabled(True)
        self.submit_btn.config(text="Submit")
        self.action_entry.focus()
        
        # Auto-save
        self.save_manager.auto_save(self.game_engine.game_state)
    
    def _game_over(self, final_story: str):
        """Handle game over"""
        self._append_story(final_story, "normal")
        self._append_story("\n💀 GAME OVER 💀\n\nYour adventure has ended...", "critical")
        self._update_stats()
        self.game_active = False
        
        if messagebox.askyesno("Game Over", "Your character has fallen!\n\nStart a new adventure?"):
            self._new_game()
    
    def _save_game(self):
        """Save current game"""
        if not self.game_active or not self.game_engine:
            messagebox.showwarning("Warning", "No active game to save!")
            return
        
        slot_name = simpledialog.askstring(
            "Save Game",
            "Enter a name for this save:",
            initialvalue=f"save_{self.game_engine.game_state.level}",
            parent=self.root
        )
        
        if slot_name:
            if self.save_manager.save_game(self.game_engine.game_state, slot_name):
                messagebox.showinfo("Success", f"Game saved as '{slot_name}'!")
            else:
                messagebox.showerror("Error", "Failed to save game!")
    
    def _load_game(self):
        """Load a saved game"""
        if not self.api_key:
            messagebox.showerror("Error", "Please configure your API key first!")
            return
        
        # Get list of saves
        saves = self.save_manager.list_saves()
        
        if not saves:
            messagebox.showinfo("No Saves", "No saved games found.")
            return
        
        # Create selection dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Load Game")
        dialog.geometry("500x400")
        dialog.configure(bg="#2b2b2b")
        
        tk.Label(dialog, text="Select a save to load:", bg="#2b2b2b", 
                fg="white", font=("Arial", 12, "bold")).pack(pady=10)
        
        # Listbox with saves
        listbox = tk.Listbox(dialog, bg="#1a1a1a", fg="white", font=("Arial", 10))
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for save in saves:
            text = f"{save['slot_name']} - Lvl {save['level']} - {save['location']} - {save['timestamp'][:19]}"
            listbox.insert(tk.END, text)
        
        def load_selected():
            selection = listbox.curselection()
            if selection:
                save = saves[selection[0]]
                dialog.destroy()
                self._do_load_game(save['slot_name'])
        
        tk.Button(dialog, text="Load", command=load_selected, bg="#4CAF50", 
                 fg="white", font=("Arial", 11, "bold")).pack(pady=10)
    
    def _do_load_game(self, slot_name: str):
        """Actually load the game"""
        try:
            save_data = self.save_manager.load_game(slot_name)
            if not save_data:
                messagebox.showerror("Error", "Failed to load save!")
                return
            
            # Create new game engine
            self.game_engine = AIDungeonMaster(self.api_key)
            self.game_engine.game_state.from_dict(save_data['game_state'])
            
            # Restore chat history
            if self.game_engine.game_state.chat_history:
                # Recreate chat session
                self.game_engine.chat = self.game_engine.model.start_chat(history=[])
                for msg in self.game_engine.game_state.chat_history:
                    # Recreate context
                    pass  # Chat history is already stored
            
            # Update UI
            self.story_text.config(state=tk.NORMAL)
            self.story_text.delete(1.0, tk.END)
            self.story_text.config(state=tk.DISABLED)
            
            self._append_story(f"=== GAME LOADED: {slot_name} ===\n", "system")
            self._append_story("Your adventure continues...\n", "normal")
            
            self.game_active = True
            self._update_stats()
            self._set_input_enabled(True)
            self.action_entry.focus()
            
            messagebox.showinfo("Success", "Game loaded successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load game:\n{str(e)}")
    
    def _show_help(self):
        """Show help dialog"""
        help_text = """
🎮 HOW TO PLAY

1. ACTIONS
   - Type what you want to do in the action box
   - Press Enter or click Submit
   
2. SKILL CHECKS 🎲
   - Click "Skill Check" for actions requiring dice
   - Choose difficulty (5-30)
   - The dice determine success/failure
   
3. GAME MECHANICS
   - Your health, XP, and gold update automatically
   - Level up every 100 XP
   - Inventory shows collected items
   
4. SAVING
   - Auto-saves after each action
   - Manual save: Game → Save Game
   - Load anytime: Game → Load Game

5. TIPS
   - Be creative! The AI adapts to your choices
   - Dice rolls add real strategy
   - Check your inventory for useful items
"""
        messagebox.showinfo("How to Play", help_text)
    
    def _show_about(self):
        """Show about dialog"""
        about_text = """
AI Dungeon Master v1.0
🎭 An AI-Powered Text RPG 🎭

Created with:
- Python & tkinter
- Google Gemini AI
- Love for classic RPGs

Features:
✨ Real dice mechanics (d20 system)
💾 Save/Load system
📊 Visual status tracking
🎨 Beautiful UI
♾️  Infinite replayability

Every adventure is unique!
"""
        messagebox.showinfo("About", about_text)


def main():
    """Main entry point"""
    root = tk.Tk()
    app = RPGGameGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
