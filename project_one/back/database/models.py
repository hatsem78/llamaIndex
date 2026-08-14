from sqlalchemy import Boolean, Column, Integer, String

from database.database import Bases


class ToDo(Bases):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    completed = Column(Boolean, default=False)