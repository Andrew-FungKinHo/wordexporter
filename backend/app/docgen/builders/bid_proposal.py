from ..components import (Firm, AlternatesExclusionsComponent, ContractTermsComponent, EstimateSummaryComponent,
                          HeaderComponent, PageSetupComponent, ScopesListComponent, SignatureComponent)
from .base import DocumentBuilder


class BidProposalDocumentBuilder(DocumentBuilder):
    """General-contractor bid: the new document type, assembled almost entirely from existing parts."""

    title = "Bid Proposal"
    file_prefix = "BidProposal"
    discipline = "General Construction"
    firm = Firm(name="Ridgeway Builders Ltd.", address="77 Bayview Ave, Toronto ON", phone="416-555-0199")

    def components(self):
        return [
            PageSetupComponent(),
            HeaderComponent(self.title),
            ScopesListComponent(),
            EstimateSummaryComponent(),
            AlternatesExclusionsComponent(),
            ContractTermsComponent(),
            SignatureComponent(),
        ]
