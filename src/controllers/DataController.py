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


    def validate_uploaded_file_asset(self, file_asset: UploadFile):
        if file_asset.content_type not in self.app_settings.FILE_ASSET_ALLOWED_TYPES:
            return False, ResponseSignal.FILE_ASSET_TYPE_NOT_SUPPORTED.value
        if file_asset.size > self.app_settings.FILE_ASSET_MAX_SIZE * self.size_scale :
            return False, ResponseSignal.FILE_ASSET_SIZE_EXCEEDED.value
        return True, ResponseSignal.FILE_ASSET_UPLOAD_SUCCEDED.value

    def generate_unique_fileassetpath(self, orig_file_asset_name: str, project_name: str):
        random_string = self.generate_random_string()
        project_path = ProjectController().get_project_path(project_name=project_name)
        cleanded_fileassetname = self.get_clean_fileassetname(
            orig_file_name=orig_file_asset_name
        )
        new_file_asset_path = Path(project_path) / (random_string + '_' + cleanded_fileassetname)

        while(Path(new_file_asset_path).exists()):
            random_string = self.generate_random_string()
            new_file_asset_path = Path(project_path) / (random_string + '_' + cleanded_fileassetname)

        new_file_asset_path.parent.mkdir(parents=True, exist_ok=True)

        return new_file_asset_path, random_string + '_' + cleanded_fileassetname

    def get_clean_fileassetname(self, orig_file_name: str):
        cleanded_fileassetname = re.sub(r'[^\w.]', '', orig_file_name.strip())
        cleanded_fileassetname = cleanded_fileassetname.replace(" ", "_")
        return cleanded_fileassetname

