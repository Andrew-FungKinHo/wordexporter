from ..components import AsaDescriptionComponent, HeaderComponent, PageSetupComponent, SignatureComponent
from .base import DocumentBuilder


class AsaDocumentBuilder(DocumentBuilder):
    """Additional Services Authorization: header, scope, fee table, signatures."""

    title = "Additional Services Authorization (A.S.A.)"
    file_prefix = "ASA"

    def components(self):
        return [PageSetupComponent(), HeaderComponent(self.title), AsaDescriptionComponent(),
                SignatureComponent(with_po=True)]
