from typing import List
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from uuid import uuid4

from database.database import SessionLocal
from database.schema import PDFResponse, PDFRequest
from service.service_crud import CRUD

router = APIRouter(prefix="/pdfs")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=PDFResponse, status_code=status.HTTP_201_CREATED)
def create_pdf(pdf: PDFRequest, db: Session = Depends(get_db)):
    return CRUD.create_pdf(db, pdf)

@router.post("/upload", response_model=PDFResponse, status_code=status.HTTP_201_CREATED)
def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_name: str = f"{uuid4()}-{file.filename}"
    return CRUD.upload_pdf(db, file, file_name)

@router.get("", response_model=List[PDFResponse])
def get_pdfs(selected: bool = None, db: Session = Depends(get_db)):
    return CRUD.read_pdfs(db, selected)

@router.get("/{id}", response_model=PDFResponse)
def get_pdf_by_id(id: int, db: Session = Depends(get_db)):
    pdf = CRUD.read_pdf(db, id)
    if pdf is None:
        raise HTTPException(status_code=404, detail='PDF not found')
    return pdf

@router.put("/{id}", response_model=PDFResponse)
def update_pdf(id: int, pdf: PDFRequest, db: Session = Depends(get_db)):
    updated_pdf = CRUD.update_pdf(db, id, pdf)
    if updated_pdf is None:
        raise HTTPException(status_code=404, detail="PDF not found")
    return updated_pdf

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_pdf(id: int, db: Session = Depends(get_db)):
    if not CRUD.delete_pdf(db, id):
        raise HTTPException(status_code=404, detail="PDF not found")
    return {"message": "PDF successfully deleted"}

