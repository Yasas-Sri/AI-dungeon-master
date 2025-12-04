"""
Configuration Manager for AI Dungeon Master
Handles persistent storage of API key and other settings
"""

import os
import json
from pathlib import Path
from typing import Optional


class ConfigManager:
    """Manages application configuration with persistent storage"""
    
    def __init__(self, config_dir: str = None):
        """Initialize config manager with config directory"""
        if config_dir is None:
            # Use user's home directory for config
            self.config_dir = os.path.join(Path.home(), ".ai_dungeon_master")
        else:
            self.config_dir = config_dir
        
        self.config_file = os.path.join(self.config_dir, "config.json")
        self._ensure_config_dir()
        self.config = self._load_config()
    
    def _ensure_config_dir(self):
        """Create config directory if it doesn't exist"""
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir, mode=0o700)  # Read/write for owner only
    
    def _load_config(self) -> dict:
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
                return {}
        return {}
    
    def _save_config(self) -> bool:
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            # Set file permissions to read/write for owner only
            os.chmod(self.config_file, 0o600)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def get_api_key(self) -> Optional[str]:
        """Get stored API key"""
        return self.config.get('api_key')
    
    def set_api_key(self, api_key: str) -> bool:
        """Store API key"""
        self.config['api_key'] = api_key
        return self._save_config()
    
    def clear_api_key(self) -> bool:
        """Remove stored API key"""
        if 'api_key' in self.config:
            del self.config['api_key']
            return self._save_config()
        return True
    
    def get_setting(self, key: str, default=None):
        """Get a configuration setting"""
        return self.config.get(key, default)
    
    def set_setting(self, key: str, value) -> bool:
        """Set a configuration setting"""
        self.config[key] = value
        return self._save_config()
    
    def has_api_key(self) -> bool:
        """Check if API key is configured"""
        api_key = self.get_api_key()
        return api_key is not None and len(api_key.strip()) > 0
    
    def get_all_settings(self) -> dict:
        """Get all configuration settings (excluding sensitive data)"""
        safe_config = self.config.copy()
        if 'api_key' in safe_config:
            safe_config['api_key'] = '***HIDDEN***'
        return safe_config
