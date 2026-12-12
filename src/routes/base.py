from fastapi import APIRouter, Depends

from ..helpers.config import get_settings, Settings

base_router = APIRouter(
    prefix='/base',
    tags=['api_v1']
)

@base_router.get('/')
def welcome(app_settings: Settings = Depends(get_settings)):
    app_name = app_settings.APP_NAME
    app_version = app_settings.APP_VERSIONs

    return {
        'app_name': app_name,
        'app_version': app_version
    }