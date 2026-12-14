import logging

import aiofiles
from fastapi import APIRouter, UploadFile, Depends, status, Request
from fastapi.responses import JSONResponse

from ..controllers import DataController, ProcessController, ProjectController
from ..helpers.config import get_settings, Settings
from ..models import ResponseSignal, ProjectModel, DataChunkModel, AssetModel, AssetTypeEnum
from ..models.db_schemas import DataChunk, Asset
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

    asset_model = await AssetModel.create_instance(
        db_client=request.app.db_client
    )

    asset_resource = Asset(
        asset_project_id=project.id,
        asset_size=file_path.stat().st_size,
        asset_name=file_id,
        asset_type=AssetTypeEnum.FILE.value,
    )

    asset_record = await asset_model.create_asset(asset=asset_resource)

    return JSONResponse(
            content={
                'signal': ResponseSignal.FILE_UPLOAD_SUCCEDED.value,
                'file_id': str(asset_record.id)
            }
    )

@data_router.post('/process/{project_id}')
async def process_endpoint(request: Request, project_id: str, process_request: ProcessRequest):
    project_model = ProjectModel(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(
        project_id=project_id
    )
    
    
    process_controller = ProcessController(project_id=project_id)
    file_content = process_controller.get_file_content(file_id= process_request.file_id)
    chunks = process_controller.get_file_chunks(file_content= file_content, 
                                                chunk_size = process_request.chunk_size, 
                                                chunk_overlap=process_request.overlap_size)
    
    if chunks is None or len(chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.PROCESSING_FAILED.value
            }
        )
    file_chunks_records = [
        DataChunk(
            chunk_text=chunk.page_content,
            chunk_metadata=chunk.metadata,
            chunk_order=i+1,
            chunk_project_id=project.id,
        )
        for i, chunk in enumerate(chunks)
    ]

    chunk_model = await DataChunkModel.create_instance(
        db_client=request.app.db_client
    )

    if process_request.do_reset == 1:
        _ = await chunk_model.delete_chunks_by_project_id(
            project_id=project.id
        )

    no_records = await chunk_model.insert_many_chunks(chunk_list=file_chunks_records)

    return JSONResponse(
        content={
            "signal": ResponseSignal.PROCESSING_SUCCCEDED.value,
            "inserted_chunks": no_records
        }
    )