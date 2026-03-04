import json
import os
from typing import Dict, Any, List

DATA_FILE = "users.json"
ANALYSIS_FILE = "analysis.json"

def load_users() -> Dict[int, Any]:
    """Load users from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            users = json.load(file)
            return {int(k): v for k, v in users.items()}
    return {}

def save_users(users: Dict[int, Any]) -> None:
    """Save users to JSON file"""
    with open(DATA_FILE, "w") as file:
        json.dump(users, file, indent=4)

def save_analysis(analysis_data: Dict[str, Any]) -> None:
    """Save analysis data to file"""
    if os.path.exists(ANALYSIS_FILE):
        with open(ANALYSIS_FILE, "r") as f:
            all_analysis = json.load(f)
    else:
        all_analysis = []
    
    all_analysis.append(analysis_data)
    
    with open(ANALYSIS_FILE, "w") as f:
        json.dump(all_analysis, f, indent=4)

def get_next_user_id(users: Dict[int, Any]) -> int:
    """Get the next available user ID"""
    if users:
        return max(users.keys()) + 1
    return 1