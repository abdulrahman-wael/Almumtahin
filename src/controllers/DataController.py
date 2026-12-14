import re

from fastapi import UploadFile
from pathlib import Path

from .BaseController import BaseController
from ..models import ResponseSignal
from .ProjectController import ProjectController

class DataController(BaseController):
    def __init__(self):
        super().__init__()
        self.size_scale = 1048576


    def validate_uploaded_file(self, file: UploadFile):
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, ResponseSignal.FILE_TYPE_NOT_SUPPORTED.value
        if file.size > self.app_settings.FILE_MAX_SIZE * self.size_scale :
            return False, ResponseSignal.FILE_SIZE_EXCEEDED.value
        return True, ResponseSignal.FILE_UPLOAD_SUCCEDED.value

    def generate_unique_filepath(self, orig_file_name: str, project_id: str):
        random_string = self.generate_random_string()
        project_path = ProjectController().get_project_path(project_id=project_id)
        cleanded_filename = self.get_clean_filename(
            orig_file_name=orig_file_name
        )
        new_file_path = Path(project_path) / (random_string + '_' + cleanded_filename)

        while(Path(new_file_path).exists()):
            random_string = self.generate_random_string()
            new_file_path = Path(project_path) / (random_string + '_' + cleanded_filename)

        new_file_path.parent.mkdir(parents=True, exist_ok=True)

        return new_file_path, random_string + '_' + cleanded_filename

    def get_clean_filename(self, orig_file_name: str):
        cleanded_filename = re.sub(r'[^\w.]', '', orig_file_name.strip())
        cleanded_filename = cleanded_filename.replace(" ", "_")
        return cleanded_filename
