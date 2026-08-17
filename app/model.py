from app.database import Base
from sqlalchemy import String
from sqlalchemy.orm import Mapped,mapped_column


class UserInfo(Base):
    __tablename__ ="User"
    id:Mapped[int] = mapped_column(primary_key=True,autoincrement=True)
    username:Mapped[str] = mapped_column(String(50),nullable=False)    
    password:Mapped[str] = mapped_column(String(255))

