from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column
from models.base import Base

class CatalogItem(Base):
    __tablename__ = 'catalog_items'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True)
    cents: Mapped[int] = mapped_column(Integer)

class Quote(Base):
    __tablename__ = 'quotes'
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey('service_orders.id'), unique=True)
    labor: Mapped[int] = mapped_column(default=0)
    parts: Mapped[int] = mapped_column(default=0)
    diagnostic: Mapped[int] = mapped_column(default=0)
    credit: Mapped[int] = mapped_column(default=0)
    approved: Mapped[bool] = mapped_column(default=False)
    notes: Mapped[str] = mapped_column(Text, default='')
    @property
    def total(self):
        return self.labor + self.parts + self.diagnostic - self.credit

class Ledger(Base):
    __tablename__ = 'financial_ledger'
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey('service_orders.id'))
    kind: Mapped[str] = mapped_column(String(20))
    cents: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Text)
    date: Mapped[str] = mapped_column(String(30))

class Setting(Base):
    __tablename__ = 'app_settings'
    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    value: Mapped[str] = mapped_column(Text)
