from .BaseController import BaseController
from .ProjectController import ProjectController
from langchain_unstructured import UnstructuredLoader
from langchain_pymupdf4llm import PyMuPDF4LLMLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from ..models import ProcessingExtension
from pathlib import Path


class ProcessController(BaseController):
    def __init__(self, project_id: str):
        super().__init__()
        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id=project_id)

    def get_file_extension(self, file_id: str):
        return Path(file_id).suffix

    def get_file_loader(self, file_id: str):
        file_ext = self.get_file_extension(file_id=file_id)
        
        file_path = self.project_path / Path(file_id)
        if not file_path.exists():
            return None

        if file_ext == ProcessingExtension.TXT.value:
            return UnstructuredLoader(file_path, encoding='utf-8')
        if file_ext == ProcessingExtension.PDF.value:
            return PyMuPDF4LLMLoader(file_path)

        return None

    def get_file_content(self, file_id: str):
        loader = self.get_file_loader(file_id)
        if loader:
            return loader.load()

        return None

    def get_file_chunks(self, file_content: list, chunk_size: int=100, chunk_overlap: int=20):
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len
        )

        chunks = splitter.split_documents(file_content)
        return chunks
