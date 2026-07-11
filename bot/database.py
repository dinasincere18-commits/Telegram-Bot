import os
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, BigInteger, Boolean, DateTime, Text, ForeignKey, func
from datetime import datetime
from typing import Optional, List

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "sqlite+aiosqlite:///data/wardrobe.db",
)


def _ensure_sqlite_parent_dir(url: str) -> None:
    """Создаёт каталог для SQLite-файла, если URL указывает на локальный файл."""
    if not url.startswith("sqlite") or ":///" not in url:
        return
    db_path = Path(url.split(":///", 1)[1])
    if db_path.parent and str(db_path.parent) not in (".", ""):
        db_path.parent.mkdir(parents=True, exist_ok=True)


_ensure_sqlite_parent_dir(DATABASE_URL)

engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    username: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    registered_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    items: Mapped[List["Item"]] = relationship("Item", back_populates="owner", cascade="all, delete-orphan")


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    photo_file_id: Mapped[str] = mapped_column(String(500), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    brand: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    color: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    size: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    condition: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="closet")  # closet, for_sale, for_exchange
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    owner: Mapped["User"] = relationship("User", back_populates="items")
    exchange_proposals: Mapped[List["ExchangeProposal"]] = relationship(
        "ExchangeProposal", foreign_keys="ExchangeProposal.target_item_id", back_populates="target_item"
    )


class ExchangeProposal(Base):
    __tablename__ = "exchange_proposals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proposer_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    target_item_id: Mapped[int] = mapped_column(Integer, ForeignKey("items.id"), nullable=False)
    offered_item_id: Mapped[int] = mapped_column(Integer, ForeignKey("items.id"), nullable=False)
    message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending, accepted, declined
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    target_item: Mapped["Item"] = relationship("Item", foreign_keys=[target_item_id], back_populates="exchange_proposals")
    offered_item: Mapped["Item"] = relationship("Item", foreign_keys=[offered_item_id])
    proposer: Mapped["User"] = relationship("User", foreign_keys=[proposer_id])


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
