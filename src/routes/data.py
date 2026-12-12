import logging

import aiofiles
from fastapi import APIRouter, UploadFile, Depends, status, Request
from fastapi.responses import JSONResponse

from ..controllers import DataController, ProcessController, ProjectController
from ..helpers.config import get_settings, Settings
from ..models import ResponseSignal, ProjectModel, DataChunkModel
from ..models.db_schemas import DataChunk
from .schemas.data import ProcessRequest

logger = logging.getLogger('favicorn.error')

data_router = APIRouter(
    prefix='/data',
    tags=['data', 'api_v1']
)


@data_router.post('/upload/{project_id}')
async def upload_data(request: Request, project_id: str, file: UploadFile,
                        app_settings: Settings = Depends(get_settings)):

    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(
        project_id=project_id
    )

    data_controller = DataController()
    is_valid, signal = data_controller.validate_uploaded_file(file=file)
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'signal': signal
            }
        )
    
    project_dir_path = ProjectController().get_project_path(project_id=project_id)
    file_path, file_id = data_controller.generate_unique_filepath(
        orig_file_name=file.filename,
        project_id=project_id
    )
    
    try: 
        async with aiofiles.open(file_path, 'wb') as f: 
            while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        logger.error(f'Error while uploading file: {e}')
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    'signal': ResponseSignal.FILE_UPLOAD_FAILED.value
                }
        )

    return JSONResponse(
            content={
                'signal': ResponseSignal.FILE_UPLOAD_SUCCEDED.value,
                'file_id': str(file_id)
            }
    )
