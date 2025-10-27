from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from .db import get_session, Base, engine
from .models import SiretSummary
from .routers import api

app = FastAPI(title="PAP/CSE Dashboard")
app.include_router(api.router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Assure la création des tables au boot (simple pour démarrer)
Base.metadata.create_all(bind=engine)

@app.get("/", response_class=HTMLResponse)
def index(request: Request, q: str = "", db: Session = Depends(get_session)):
    qs = db.query(SiretSummary)
    if q:
        like = f"%{q}%"
        qs = qs.filter((SiretSummary.siret.like(like)) | (SiretSummary.raison_sociale.ilike(like)))
    rows = qs.order_by(SiretSummary.date_pap_c5.desc().nullslast()).limit(100).all()
    return templates.TemplateResponse("index.html", {"request": request, "rows": rows, "q": q})

@app.get("/siret/{siret}", response_class=HTMLResponse)
def siret_page(siret: str, request: Request, db: Session = Depends(get_session)):
    row = db.query(SiretSummary).get(siret)
    return templates.TemplateResponse("siret.html", {"request": request, "row": row})
