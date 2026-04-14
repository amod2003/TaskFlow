from sqlalchemy import Column, String, Text

from app.db.base_class import Base


class Category(Base):
    __tablename__ = "categories"

    name = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
