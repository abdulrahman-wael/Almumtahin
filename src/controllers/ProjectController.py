from .BaseController import BaseController
from pathlib import Path

class ProjectController(BaseController):
    def __init__(self):
        super().__init__()
    def get_project_path(self, project_id: str):
        return (Path(self.files_dir) / project_id ).mkdir(exist_ok=True)