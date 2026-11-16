from fastapi import APIRouter, UploadFile, Depends, status
from fastapi.responses import JSONResponse
from ..controllers import DataController, ProjectController
from ..helpers.config import get_settings, Settings
# import aiofiles # TODO: uncomment
import io
from ..models import ResponseSignal
from pathlib import Path
import logging

logger = logging.getLogger('favicorn.error')

data_router = APIRouter(
    prefix='/data',
    tags=['data']
)


@data_router.post('/upload/{project_id}')
async def upload_data(project_id: str, file: UploadFile,
                        app_settings: Settings = Depends(get_settings)):

    data_controller = DataController()
    is_valid, signal = data_controller.validate_uploaded_file(file=file)
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'signal': signal
            }
        )
    
    file_path, file_id = data_controller.generate_unique_filepath(
        orig_file_name=file.filename,
        project_id=project_id
    )
    
    # try: # TODO download and uncomment
        # async with aiofiles.open(file_path, 'wb') as f: 
        #     while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
        #         await f.write(chunk)
    # except Exception as e:
        # logger.error(f'Errro while uploading file: {e}')
        # return JSONResponse(
                # status_code=status.HTTP_400_BAD_REQUEST,
        #         content={
        #             'signal': ResponseSignal.FILE_UPLOAD_FAILED.value
        #         }
        # )

    async with io.open(file_path, 'wb') as f: 
        while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
            await f.write(chunk)

    return JSONResponse(
            content={
                'signal': ResponseSignal.FILE_UPLOAD_SUCCEDED.value,
                'file_id': file_id
            }
    )
