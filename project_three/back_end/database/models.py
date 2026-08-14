from sqlalchemy import Boolean, Column, LargeBinary, Integer, Text

from database.database import Bases


class PDF(Bases):
    __tablename__ = "pdfs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(Text)
    file = Column(Text)
    selected = Column(Boolean, default=False)
