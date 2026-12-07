from ..components import (AdministrationFeeTableComponent, ConsultantTableComponent, ContractTermsComponent,
                          FeeTablesComponent, HeaderComponent, PageSetupComponent, ScopesListComponent,
                          SignatureComponent)
from .base import DocumentBuilder


class FeeProposalDocumentBuilder(DocumentBuilder):
    """Full proposal: scopes, fee tables, consultant tables, admin fees, contract terms, signatures."""

    title = "Fee Proposal"
    file_prefix = "FeeProposal"

    def components(self):
        return [
            PageSetupComponent(),
            HeaderComponent(self.title),
            ScopesListComponent(),
            FeeTablesComponent(),
            ConsultantTableComponent(),
            AdministrationFeeTableComponent(),
            ContractTermsComponent(),
            SignatureComponent(),
        ]
