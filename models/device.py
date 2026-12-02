# -*- coding: utf-8 -*-
from __future__ import annotations

from sqlalchemy import (
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from models.base import Base, utc_now


class Device(Base):

    __tablename__ = "devices"

    __table_args__ = (
        Index("ix_devices_customer_id", "customer_id"),
        Index("ix_devices_serial_number", "serial_number"),
    )

    # Identificador
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    # Relacionamento com cliente
    customer_id: Mapped[int] = mapped_column(
        ForeignKey(
            "customers.id",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    # Identificação
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    manufacturer: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    model: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    serial_number: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    # Especificações técnicas
    processor: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    ram: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    storage: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    operating_system: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    # Condições do recebimento
    physical_condition: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    accessories_received: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Controle
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        default=utc_now,
        nullable=False
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime,
        default=utc_now,
        onupdate=utc_now,
        nullable=False
    )

    # Relacionamento com cliente
    customer: Mapped["Customer"] = relationship(
        "Customer",
        back_populates="devices"
    )

    def __repr__(self):
        return (
            f"<Device(id={self.id}, "
            f"category='{self.category}', "
            f"model='{self.model}')>"
        )
