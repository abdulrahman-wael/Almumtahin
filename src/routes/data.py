from fastapi import APIRouter, UploadFile, Depends, status
from fastapi.responses import JSONResponse
from ..controllers import DataController
from ..helpers.config import get_settings, Settings

data_router = APIRouter(
    prefix='/data',
    tags=['data']
)


@data_router.post('/upload/{project_id}')
async def upload_data(project_id: str, file: UploadFile):

    is_valid, signal = DataController().validate_uploaded_file(file=file)
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'signal': signal
            }
        )
    return signal
    