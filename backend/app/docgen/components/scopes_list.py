from .. import prosemirror
from .base import RenderContext


class ScopesListComponent:
    """SCOPE OF WORK: every included phase, with its rich-text scope from the editor."""

    name = "Scope of work"

    def render(self, ctx: RenderContext) -> None:
        s = ctx.styler
        s.section_heading(f"Scope of Work – {ctx.discipline}")
        s.paragraph("Our proposal is based on the following detailed understanding of the scope "
                    "of work items required to complete this project:")
        phases = [ph for ph in ctx.project.phases if ph.included]
        if not phases:
            s.placeholder_notice("No phases selected for this proposal")
            ctx.warn("No phases included")
        for phase in phases:
            s.heading(phase.name, 2)
            if prosemirror.is_empty(phase.scope):
                s.placeholder_notice(f"Scope for '{phase.name}' not yet written")
                ctx.warn(f"Empty scope: {phase.name}")
                continue
            prosemirror.render(ctx.doc, phase.scope, warnings=ctx.warnings)
