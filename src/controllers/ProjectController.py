from .BaseController import BaseController
from pathlib import Path

class ProjectController(BaseController):
    def __init__(self):
        super().__init__()
    def get_project_path(self, project_name: str):
        project_path = Path(self.file_assets_dir) / project_name
        project_path.mkdir(exist_ok=True)
        return project_path