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


@data_router.post('/upload/{project_name}')
async def upload_data(request: Request, project_name: str, file_asset: UploadFile,
                        app_settings: Settings = Depends(get_settings)):

    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(
        project_name=project_name
    )

    data_controller = DataController()
    is_valid, signal = data_controller.validate_uploaded_file_asset(file_asset=file_asset)
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                'signal': signal
            }
        )
    
    project_dir_path = ProjectController().get_project_path(project_name=project_name)
    file_asset_path, file_asset_name = data_controller.generate_unique_fileassetpath(
        orig_file_asset_name=file_asset.filename,
        project_name=project_name
    )
    
    try: 
        async with aiofiles.open(file_asset_path, 'wb') as f: 
            while chunk := await file_asset.read(app_settings.FILE_ASSET_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        logger.error(f'Error while uploading file asset: {e}')
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    'signal': ResponseSignal.FILE_ASSET_UPLOAD_FAILED.value
                }
        )

    asset_model = await AssetModel.create_instance(
        db_client=request.app.db_client
    )

    asset_resource = Asset(
        asset_project_id=project.id,
        asset_size=file_asset_path.stat().st_size,
        asset_name=file_asset_name,
        asset_type=AssetTypeEnum.FILE.value,
    )

    asset_record = await asset_model.create_asset(asset=asset_resource)

    return JSONResponse(
            content={
                'signal': ResponseSignal.FILE_ASSET_UPLOAD_SUCCEDED.value,
                'file_asset_name': str(asset_record.asset_name)
            }
    )

@data_router.post('/process/{project_name}')
async def process_endpoint(request: Request, project_name: str, process_request: ProcessRequest):
    project_model = ProjectModel(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(
        project_name=project_name
    )
    
    
    process_controller = ProcessController(project_name=project_name)
    
    asset_model = await AssetModel.create_instance(
        db_client=request.app.db_client
    )

    file_asset_ids_and_names = {}
    if process_request.file_asset_name:
        target_file_asset = await asset_model.get_one_asset(
            asset_name=process_request.file_asset_name
        )

        if target_file_asset is None:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": ResponseSignal.FILE_ASSET_ID_ERROR.value,
                }
            )

        file_asset_ids_and_names = {
            target_file_asset.id : target_file_asset.asset_name
        }
    else:
        target_file_assets = await asset_model.get_all_project_assets(
            asset_project_id=project.id,
            asset_type=AssetTypeEnum.FILE.value
        )
        file_asset_ids_and_names={
            file_asset.id: file_asset.asset_name
            for file_asset in target_file_assets
        }

    if file_asset_ids_and_names == {}:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.NO_FILES_EXISTING.value
            }
        ) 

    chunk_model = await DataChunkModel.create_instance(
            db_client=request.app.db_client
        )

    if process_request.do_reset == 1:
        _ = await chunk_model.delete_chunks_by_project_id(
            project_id=project.id
        )

    no_records = 0
    processed_file_assets = 0
    for file_asset_id, file_asset_name in file_asset_ids_and_names.items():
        file_asset_content = process_controller.get_file_asset_content(file_asset_name=file_asset_name)
        chunks = process_controller.get_file_asset_chunks(file_asset_content= file_asset_content, 
                                                    chunk_size = process_request.chunk_size, 
                                                    chunk_overlap=process_request.overlap_size)
        
        if chunks is None or len(chunks) == 0:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": ResponseSignal.PROCESSING_FAILED.value
                }
            )
        file_asset_chunks_records = [
            DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=i+1,
                chunk_project_id=project.id,
                chunk_asset_id=file_asset_id
            )
            for i, chunk in enumerate(chunks)
        ]

        no_records += await chunk_model.insert_many_chunks(chunk_list=file_asset_chunks_records)
        processed_file_assets+=1

    return JSONResponse(
        content={
            "signal": ResponseSignal.PROCESSING_SUCCCEDED.value,
            "inserted_chunks": no_records,
            "processed_file_assets": processed_file_assets
        }
    )