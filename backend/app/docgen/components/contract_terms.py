from .base import RenderContext


class ContractTermsComponent:
    name = "Contract terms"

    def render(self, ctx: RenderContext) -> None:
        s = ctx.styler
        if not ctx.project.terms:
            return
        s.heading("Terms & Conditions", 2)
        for term in ctx.project.terms:
            ctx.doc.add_paragraph(term, style="List Number")
