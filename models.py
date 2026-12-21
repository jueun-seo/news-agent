# from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

from datetime import datetime

class Article(Base):
    __tablename__ = 'articles'

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str]
    title: Mapped[str]
    link: Mapped[str] = mapped_column(unique=True)
    published: Mapped[datetime]
    summary: Mapped[str]