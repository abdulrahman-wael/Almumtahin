import random
import string

from pathlib import Path

from ..helpers.config import get_settings

class BaseController():
    def __init__(self):
        self.app_settings = get_settings()
        self.file_assets_dir = Path(__file__).resolve().parents[1] / 'assets/files'
        self.db_path = Path(__file__).resolve().parents[1] / 'assets/db'
    
    def generate_random_string(self, length: int=12):
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))