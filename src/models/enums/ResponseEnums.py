from enum import Enum 

class ResponseSignal(Enum):
    FILE_TYPE_NOT_SUPPORTED = 'file_type_not_supported'
    FILE_SIZE_EXCEEDED = 'allowed_file_size_exceeded'
    FILE_UPLOAD_SUCCEDED = 'file_upload_succeded'
    FILE_UPLOAD_FAILED = 'file_upload_failed'
    PROCESSING_FAILED = 'processing_failed'
    PROCESSING_SUCCCEDED = 'processing_succeded'
    
    