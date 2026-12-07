"""FastAPI app: project CRUD (the 'database') + the Word export endpoint."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from urllib.parse import quote

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from .docgen.service import WordDocumentGenerationService
from .models import DocumentGenerationRequest, Project
from .seed import projects as seed_projects

app = FastAPI(title="Word Exporter Demo")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
                   expose_headers=["Content-Disposition", "X-Document-Warnings"])

DB: dict[str, Project] = seed_projects()


def load_project(project_id: str) -> Project:
    if project_id not in DB:
        raise HTTPException(404, f"Project {project_id} not found")
    return DB[project_id].model_copy(deep=True)


service = WordDocumentGenerationService(load_project)


@app.get("/api/projects")
def list_projects() -> list[dict]:
    return [{"id": p.id, "name": p.name, "number": p.number} for p in DB.values()]


@app.get("/api/projects/{project_id}")
def get_project(project_id: str) -> Project:
    return load_project(project_id)


@app.put("/api/projects/{project_id}")
def save_project(project_id: str, project: Project) -> Project:
    if project_id != project.id:
        raise HTTPException(400, "id mismatch")
    project.updated_at = datetime.now(timezone.utc).isoformat()
    DB[project_id] = project
    return project


@app.post("/api/reset")
def reset() -> dict:
    DB.clear()
    DB.update(seed_projects())
    return {"ok": True}


@app.post("/api/documents")
def generate_document(request: DocumentGenerationRequest) -> Response:
    result = service.generate(request)
    return Response(
        content=result.content,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(result.filename)}",
            "X-Document-Warnings": quote(json.dumps(result.warnings)),
        },
    )
