from typing import Any

from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException
from botocore.exceptions import NoCredentialsError

from config.config import Settings
from database.models import PDF
from database.schema import PDFRequest


class CRUD:

    def __init__(self, **values: Any):
        super().__init__(**values)


    @staticmethod
    def create_pdf(db: Session, pdf: PDFRequest):
        db_pdf = PDF(name=pdf.name, selected=pdf.selected, file=pdf.file)
        db.add(db_pdf)
        db.commit()
        db.refresh(db_pdf)
        return db_pdf

    @staticmethod
    def read_pdfs(db: Session, selected: bool = None):
        if selected is None:
            return db.query(PDF).all()
        else:
            return db.query(PDF).filter(PDF.selected == selected).all()

    @staticmethod
    def read_pdf(db: Session, id: int):
        return db.query(PDF).filter(PDF.id == id).first()

    @staticmethod
    def update_pdf(db: Session, id: int, pdf: PDFRequest):
        db_pdf = db.query(PDF).filter(PDF.id == id).first()
        if db_pdf is None:
            return None
        update_data = pdf.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_pdf, key, value)
        db.commit()
        db.refresh(db_pdf)
        return db_pdf

    @staticmethod
    def delete_pdf(db: Session, id: int):
        db_pdf = db.query(PDF).filter(PDF.id == id).first()
        if db_pdf is None:
            return None
        db.delete(db_pdf)
        db.commit()
        return True

    @staticmethod
    def upload_pdf(db: Session, file: UploadFile, file_name: str):
        s3_client = Settings().get_s3_client()
        BUCKET_NAME = Settings().AWS_S3_BUCKETT

        try:
            s3_client.upload_fileobj(
                file.file,
                BUCKET_NAME,
                file_name
            )
            file_url = f'https://{BUCKET_NAME}.s3.amazonaws.com/{file_name}'

            db_pdf = PDF(name=file.filename, selected=False, file=file_url)
            db.add(db_pdf)
            db.commit()
            db.refresh(db_pdf)
            return db_pdf
        except NoCredentialsError:
            raise HTTPException(status_code=500, detail="Error in AWS credentials")
