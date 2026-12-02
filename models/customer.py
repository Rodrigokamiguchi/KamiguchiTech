# -*- coding: utf-8 -*-
from __future__ import annotations

from sqlalchemy import (
    String,
    Text,
    Boolean,
    DateTime,
    Index,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from models.base import Base, utc_now


class Customer(Base):

    __tablename__ = "customers"

    __table_args__ = (
        Index("ix_customers_full_name", "full_name"),
        Index("ix_customers_phone", "phone"),
    )

    # Identificador
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    # Informações pessoais
    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    # CPF: armazenar somente o valor criptografado.
    # A implementação da criptografia virá em uma etapa
    # própria. Nunca inserir CPF em texto aberto.
    cpf_encrypted: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # HMAC do CPF para futura prevenção de duplicidades.
    # Não utilizar hash simples de CPF.
    cpf_fingerprint: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        unique=True
    )

    # Contato
    email: Mapped[str | None] = mapped_column(
        String(254),
        nullable=True
    )

    phone: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Observações internas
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

    # Relacionamento com equipamentos
    devices: Mapped[list["Device"]] = relationship(
        "Device",
        back_populates="customer"
    )

    def __repr__(self):
        return (
            f"<Customer(id={self.id}, "
            f"name='{self.full_name}')>"
        )
