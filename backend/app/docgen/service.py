"""WordDocumentGenerationService: request in, .docx bytes out. The only thing the API talks to."""

from ..models import DocumentGenerationRequest, DocumentType, Project
from .builders import (AsaDocumentBuilder, BidProposalDocumentBuilder, BuildResult, DocumentBuilder,
                       FeeProposalDocumentBuilder)

BUILDERS: dict[DocumentType, type[DocumentBuilder]] = {
    DocumentType.fee_proposal: FeeProposalDocumentBuilder,
    DocumentType.asa: AsaDocumentBuilder,
    DocumentType.bid_proposal: BidProposalDocumentBuilder,
}


class WordDocumentGenerationService:
    def __init__(self, load_project):
        self._load_project = load_project

    def generate(self, request: DocumentGenerationRequest) -> BuildResult:
        project: Project = self._load_project(request.project_id)  # always the last *saved* state
        return BUILDERS[request.document_type]().build(project)
