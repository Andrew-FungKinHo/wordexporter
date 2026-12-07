"""Fictional demo data (no real client data)."""

from datetime import date
from decimal import Decimal as D

from .models import AdditionalService, Consultant, CostLine, Estimate, Party, Phase, Project


def bullets(*items: str, intro: str | None = None) -> dict:
    content = []
    if intro:
        content.append({"type": "paragraph", "content": [{"type": "text", "text": intro}]})
    content.append({"type": "bulletList", "content": [
        {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": t}]}]}
        for t in items
    ]})
    return {"type": "doc", "content": content}


TERMS = [
    "Fees are valid for 60 days from the date of this proposal.",
    "Invoices are issued monthly based on percentage of completion and are payable within 30 days.",
    "Reimbursable expenses (printing, courier, municipal fees) are billed at cost plus 10%.",
    "Services beyond the scope above will be authorized in writing via an Additional Services Authorization.",
]


def projects() -> dict[str, Project]:
    harbourview = Project(
        id="harbourview",
        name="Harbourview Residences",
        number="26.118P01",
        address="2200 Lakeshore Blvd W, Toronto ON",
        date=date(2026, 12, 7),
        description="Prepare documentation for a 15-storey seniors residence, aligned with the plans received "
                    "from Meridian Planning dated June 12, 2026.",
        client=Party(name="Lakeshore Living Developments", contact="Priya Raman, Development Manager",
                     address="55 Front St E, Toronto ON"),
        prepared_by=Party(name="Jordan Lee", contact="Principal"),
        phases=[
            Phase(id="coa", name="Committee of Adjustment", fee=D("35000"), scope=bullets(
                "Preparation of documents for minor variance submission.",
                "Coordination with Client and consultants.",
                "Attendance at meetings with municipality.",
                "If required, preparation of high-resolution renderings will be additional.")),
            Phase(id="spa", name="Site Plan Approval", fee=D("38000"), scope=bullets(
                "Preparation of documents for site plan approval submission, including a maximum of 1 "
                "submission with minor revisions.",
                "Attendance at bi-weekly meetings with Client and consultants.",
                "Significant changes driven by the Client or municipality will be additional.")),
            Phase(id="dd", name="Design Development", fee=D("120000"), scope=bullets(
                "Attendance at bi-weekly meetings with Client and consultants.",
                "Preparation of design development documents incorporating consultant design input.",
                "Preparation of dimensioned unit plans assuming 20 unit types, with 2 revisions.")),
            Phase(id="bp", name="Building Permit Construction Documents", fee=D("210000"), scope=bullets(
                "Preparation of documents for submission of building permit application.",
                "Coordination with Client and consultants.",
                "If required, preparation of revisions to completed building permit documents to address "
                "zoning, SPA comments and/or Client revisions will be additional.")),
            Phase(id="tender", name="Tender Construction Documents", fee=D("175000"), scope=bullets(
                "Preparation of construction documents for tender by Client.",
                "Preparation of reflected ceiling plans and project specifications.")),
            Phase(id="ca", name="Contract Administration", fee=D("255000"), scope=bullets(
                "The budgeted Contract Administration fee is based on an estimated 30 month construction schedule.",
                "Review of shop drawing and material submissions, with a maximum of 2 submittals.",
                "Review and response to requests for clarification.")),
            Phase(id="rd", name="Record Drawings", fee=D("15000"), scope=bullets(
                "Preparation of record drawings based on issued change documentation and as-built markups.")),
            Phase(id="sv", name="Site Visits", quantity=32, unit_rate=D("1000"), scope=bullets(
                "Attendance at 32 site visits during construction for meetings, mock-up review and/or general "
                "coordination.")),
        ],
        consultants=[
            Consultant(discipline="Structural", firm="Keystone Structural Ltd.", fee=D("86000")),
            Consultant(discipline="Mechanical & Electrical", firm="Bluewater MEP Engineers", fee=D("142000")),
            Consultant(discipline="Landscape", firm="Greenfield Landscape Studio", fee=D("24000")),
        ],
        terms=TERMS,
        asa=AdditionalService(
            number="ASA-004",
            description=bullets("Additional rezoning resubmission requested by the City following the second "
                                "round of comments.", "Two additional high-resolution renderings for public "
                                "consultation."),
            items=[Consultant(discipline="Rezoning resubmission", fee=D("18500")),
                   Consultant(discipline="High-resolution renderings (2)", fee=D("6000"))],
        ),
    )

    riverside = Project(
        id="riverside",
        name="Riverside Elementary School – Gym Addition",
        number="RFB-2026-0412",
        address="480 River Rd, Ottawa ON",
        date=date(2026, 12, 7),
        description="Lump-sum bid for a 9,400 sf single-storey gymnasium addition with change rooms, "
                    "per drawings A0.0–A5.2 and specifications dated November 3, 2026.",
        client=Party(name="Ottawa-Carleton District School Board", contact="Facilities Procurement"),
        prepared_by=Party(name="Sam Okafor", contact="Chief Estimator"),
        phases=[
            Phase(id="site", name="Sitework & Foundations", scope=bullets(
                "Excavation, engineered fill and spread footings per S-series drawings.",
                "Relocation of existing storm main as shown on C2.1.")),
            Phase(id="shell", name="Structure & Envelope", scope=bullets(
                "Structural steel frame with open-web joists and steel deck.",
                "Insulated metal panel and brick veneer envelope; TPO roofing.")),
            Phase(id="interiors", name="Interiors & Systems", scope=bullets(
                "Sport flooring, acoustic wall panels, change-room finishes.",
                "Extension of existing HVAC, plumbing and fire suppression systems.")),
        ],
        estimate=Estimate(
            lines=[
                CostLine(division="01", description="Site supervision, temp facilities", cost=D("212000")),
                CostLine(division="03", description="Footings, slab on grade", cost=D("318500")),
                CostLine(division="05", description="Structural steel & deck", cost=D("486000")),
                CostLine(division="07", description="Roofing, metal panel, insulation", cost=D("402750")),
                CostLine(division="08", description="Doors, frames, hardware, glazing", cost=D("138900")),
                CostLine(division="09", description="Sport flooring, drywall, paint", cost=D("356200")),
                CostLine(division="21", description="Sprinkler extension", cost=D("64300")),
                CostLine(division="22", description="Plumbing", cost=D("118400")),
                CostLine(division="23", description="HVAC", cost=D("297600")),
                CostLine(division="26", description="Electrical & lighting", cost=D("221800")),
                CostLine(division="31", description="Excavation & backfill", cost=D("143250")),
            ],
            alternates=[
                CostLine(division="09", description="Alt. 1 – Maple hardwood sport floor in lieu of PU", cost=D("84500")),
                CostLine(division="26", description="Alt. 2 – Delete scoreboard rough-in", cost=D("-12800")),
            ],
            exclusions=[
                "Hazardous material abatement.",
                "Building permit and development charges (paid by Owner).",
                "Winter heating and hoarding beyond February 28, 2027.",
                "Furniture, fixtures and gym equipment unless noted.",
            ],
        ),
        terms=["Bid price is valid for 60 days after bid closing.",
               "Price assumes CCDC 2 – 2020 Stipulated Price Contract.",
               "Schedule: 9 months from notice to proceed."],
    )
    return {p.id: p for p in (harbourview, riverside)}
