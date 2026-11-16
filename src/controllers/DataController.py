from fastapi import UploadFile
from ..models import ResponseSignal
from .BaseController import BaseController
from .ProjectController import ProjectController
import re
from pathlib import Path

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
        new_file_path = Path(project_path) / cleanded_filename / random_string

        while(Path(new_file_path).exists):
            random_string = self.generate_random_string()
            new_file_path = Path(project_path) / cleanded_filename / random_string

        return new_file_path, Path(cleanded_filename) / random_string

    def get_clean_filename(self, orig_file_name: str):
        cleanded_filename = re.sub(r'[^\w.]', '', orig_file_name.strip()) # TODO what is this!!
        cleanded_filename = cleanded_filename.replace(" ", "_")
        return cleanded_filename
