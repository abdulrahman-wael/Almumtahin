from enum import Enum 

class ResponseSignal(Enum):
    FILE_ASSET_TYPE_NOT_SUPPORTED = 'file_type_not_supported'
    FILE_ASSET_SIZE_EXCEEDED = 'allowed_file_size_exceeded'
    FILE_ASSET_UPLOAD_SUCCEDED = 'file_upload_succeded'
    FILE_ASSET_UPLOAD_FAILED = 'file_upload_failed'
    PROCESSING_FAILED = 'processing_failed'
    PROCESSING_SUCCCEDED = 'processing_succeded'
    NO_FILE_ASSETS_EXISTING = 'no_files_existing'
    FILE_ASSET_ID_ERROR = 'file_id_error'
    