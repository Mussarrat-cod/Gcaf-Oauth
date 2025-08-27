import csv
import os
from typing import List, Dict, Optional
from pydantic import BaseModel

class User(BaseModel):
    email: str
    name: Optional[str] = None

class CSVUserManager:
    def __init__(self, csv_file: str = "users.csv"):
        self.csv_file = csv_file
        self._ensure_csv_exists()
    
    def _ensure_csv_exists(self):
        """Create the CSV file with headers if it doesn't exist"""
        if not os.path.exists(self.csv_file):
            with open(self.csv_file, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["email", "name"])
    
    def get_user(self, email: str) -> Optional[User]:
        """Get a user by email"""
        with open(self.csv_file, mode='r', newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['email'].lower() == email.lower():
                    return User(**row)
        return None
    
    def user_exists(self, email: str) -> bool:
        """Check if a user exists in the CSV"""
        return self.get_user(email) is not None
    
    def add_user(self, user: User) -> bool:
        """Add a new user to the CSV if they don't already exist"""
        if self.user_exists(user.email):
            return False
            
        with open(self.csv_file, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([user.email, user.name])
        return True
    
    def get_all_users(self) -> List[User]:
        """Get all users from the CSV"""
        users = []
        with open(self.csv_file, mode='r', newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                users.append(User(**row))
        return users

# Create a global instance to be used across the application
user_manager = CSVUserManager()
