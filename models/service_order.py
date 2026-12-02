# -*- coding: utf-8 -*-
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import (
    String,
    Text,
    DateTime,
    Date,
    ForeignKey,
    Index,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from models.base import Base, utc_now


# ==========================================================
# STATUS DAS ORDENS DE SERVIÇO
# ==========================================================

class OrderStatus:
    RECEIVED = "RECEIVED"
    DIAGNOSIS = "DIAGNOSIS"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    WAITING_PAYMENT = "WAITING_PAYMENT"
    WAITING_PARTS = "WAITING_PARTS"
    WAITING_CUSTOMER = "WAITING_CUSTOMER"
    WAITING_PASSWORD = "WAITING_PASSWORD"
    IN_PROGRESS = "IN_PROGRESS"
    PAUSED = "PAUSED"
    TESTING = "TESTING"
    READY_FOR_PICKUP = "READY_FOR_PICKUP"
    DELIVERED = "DELIVERED"
    CANCELED = "CANCELED"

    LABELS = {
        RECEIVED: "Recebido",
        DIAGNOSIS: "Em diagnóstico",
        WAITING_APPROVAL: "Aguardando aprovação",
        WAITING_PAYMENT: "Aguardando pagamento",
        WAITING_PARTS: "Aguardando peças",
        WAITING_CUSTOMER: "Aguardando cliente",
        WAITING_PASSWORD: "Aguardando senha",
        IN_PROGRESS: "Em manutenção",
        PAUSED: "Pausado",
        TESTING: "Em testes",
        READY_FOR_PICKUP: "Disponível para retirada",
        DELIVERED: "Entregue",
        CANCELED: "Cancelado",
    }

    ALL = tuple(LABELS.keys())
    CLOSED = frozenset((DELIVERED, CANCELED))


# ==========================================================
# MODELO: ORDEM DE SERVIÇO
# ==========================================================

class ServiceOrder(Base):

    __tablename__ = "service_orders"

    __table_args__ = (
        Index(
            "ix_service_orders_customer_id",
            "customer_id"
        ),
        Index(
            "ix_service_orders_device_id",
            "device_id"
        ),
        Index(
            "ix_service_orders_status",
            "status"
        ),
        Index(
            "ix_service_orders_received_at",
            "received_at"
        ),
    )

    # Identificador interno
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    # Código público da OS
    order_code: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False,
        default=lambda: f"TEMP-{uuid4().hex}"
    )

    @property
    def protocol(self):
        # Data de criação imutável, convertida para o horário de Brasília.
        stamp = self.created_at
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        day = stamp.astimezone(timezone(timedelta(hours=-3)))
        return f"KTECH-{day:%Y%m%d}-{self.id:04d}"

    # Relacionamento com cliente
    customer_id: Mapped[int] = mapped_column(
        ForeignKey(
            "customers.id",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    # Relacionamento com equipamento
    device_id: Mapped[int] = mapped_column(
        ForeignKey(
            "devices.id",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    # Status da OS
    status: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        default=OrderStatus.RECEIVED
    )

    # Problema relatado pelo cliente
    reported_problem: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    # Fotografia textual das condições no recebimento
    physical_condition: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Acessórios recebidos nesta OS
    accessories_received: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Observações sobre o recebimento
    intake_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Datas
    received_at: Mapped[DateTime] = mapped_column(
        DateTime,
        nullable=False,
        default=utc_now
    )

    expected_completion_date: Mapped[Date | None] = mapped_column(
        Date,
        nullable=True
    )

    delivered_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    canceled_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    # Controle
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

    # Relacionamentos ORM
    customer: Mapped["Customer"] = relationship(
        "Customer"
    )

    device: Mapped["Device"] = relationship(
        "Device"
    )

    status_history: Mapped[list["ServiceOrderStatusHistory"]] = (
        relationship(
            "ServiceOrderStatusHistory",
            back_populates="service_order",
            order_by="ServiceOrderStatusHistory.changed_at"
        )
    )

    def __repr__(self):

        return (
            f"<ServiceOrder("
            f"id={self.id}, "
            f"code='{self.order_code}', "
            f"status='{self.status}')>"
        )


# ==========================================================
# MODELO: HISTÓRICO DE STATUS DA OS
# ==========================================================

class ServiceOrderStatusHistory(Base):

    __tablename__ = "service_order_status_history"

    __table_args__ = (
        Index(
            "ix_order_history_order_id",
            "service_order_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    service_order_id: Mapped[int] = mapped_column(
        ForeignKey(
            "service_orders.id",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    previous_status: Mapped[str | None] = mapped_column(
        String(40),
        nullable=True
    )

    new_status: Mapped[str] = mapped_column(
        String(40),
        nullable=False
    )

    reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    changed_by: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    changed_at: Mapped[DateTime] = mapped_column(
        DateTime,
        default=utc_now,
        nullable=False
    )

    service_order: Mapped["ServiceOrder"] = relationship(
        "ServiceOrder",
        back_populates="status_history"
    )
