"""
Save/Load System for AI Dungeon Master
Handles game state persistence using pickle
"""

import pickle
import os
from typing import Optional
from datetime import datetime
import json


class SaveManager:
    """Manages saving and loading game states"""
    
    def __init__(self, save_directory: str = "saves"):
        self.save_directory = save_directory
        self._ensure_save_directory()
    
    def _ensure_save_directory(self):
        """Create saves directory if it doesn't exist"""
        if not os.path.exists(self.save_directory):
            os.makedirs(self.save_directory)
    
    def save_game(self, game_state, slot_name: str = "quicksave") -> bool:
        """
        Save game state to a file
        Returns True if successful
        """
        try:
            save_data = {
                "timestamp": datetime.now().isoformat(),
                "game_state": game_state.to_dict(),
                "version": "1.0"
            }
            
            filename = self._get_save_path(slot_name)
            with open(filename, 'wb') as f:
                pickle.dump(save_data, f)
            
            # Also save a human-readable JSON version for debugging
            json_filename = filename.replace('.sav', '.json')
            with open(json_filename, 'w') as f:
                json.dump(save_data, f, indent=2, default=str)
            
            return True
        except Exception as e:
            print(f"Error saving game: {e}")
            return False
    
    def load_game(self, slot_name: str = "quicksave") -> Optional[dict]:
        """
        Load game state from a file
        Returns save_data dict or None if failed
        """
        try:
            filename = self._get_save_path(slot_name)
            if not os.path.exists(filename):
                return None
            
            with open(filename, 'rb') as f:
                save_data = pickle.load(f)
            
            return save_data
        except Exception as e:
            print(f"Error loading game: {e}")
            return None
    
    def delete_save(self, slot_name: str) -> bool:
        """Delete a save file"""
        try:
            filename = self._get_save_path(slot_name)
            json_filename = filename.replace('.sav', '.json')
            
            if os.path.exists(filename):
                os.remove(filename)
            if os.path.exists(json_filename):
                os.remove(json_filename)
            
            return True
        except Exception as e:
            print(f"Error deleting save: {e}")
            return False
    
    def list_saves(self) -> list:
        """
        List all available save files
        Returns list of tuples: (slot_name, timestamp, level, health)
        """
        saves = []
        
        for filename in os.listdir(self.save_directory):
            if filename.endswith('.sav'):
                slot_name = filename[:-4]  # Remove .sav extension
                try:
                    save_data = self.load_game(slot_name)
                    if save_data:
                        game_state = save_data.get('game_state', {})
                        saves.append({
                            'slot_name': slot_name,
                            'timestamp': save_data.get('timestamp', 'Unknown'),
                            'level': game_state.get('level', 1),
                            'health': game_state.get('health', 0),
                            'max_health': game_state.get('max_health', 100),
                            'location': game_state.get('location', 'Unknown')
                        })
                except:
                    continue
        
        # Sort by timestamp, newest first
        saves.sort(key=lambda x: x['timestamp'], reverse=True)
        return saves
    
    def _get_save_path(self, slot_name: str) -> str:
        """Get full path for a save file"""
        # Sanitize slot name
        safe_name = "".join(c for c in slot_name if c.isalnum() or c in (' ', '_', '-'))
        return os.path.join(self.save_directory, f"{safe_name}.sav")
    
    def auto_save(self, game_state) -> bool:
        """Quick auto-save to a dedicated slot"""
        return self.save_game(game_state, "autosave")
    
    def get_save_info(self, slot_name: str) -> Optional[dict]:
        """Get information about a save without fully loading it"""
        try:
            save_data = self.load_game(slot_name)
            if save_data:
                game_state = save_data.get('game_state', {})
                return {
                    'slot_name': slot_name,
                    'timestamp': save_data.get('timestamp', 'Unknown'),
                    'level': game_state.get('level', 1),
                    'health': game_state.get('health', 0),
                    'max_health': game_state.get('max_health', 100),
                    'location': game_state.get('location', 'Unknown'),
                    'gold': game_state.get('gold', 0)
                }
            return None
        except:
            return None
