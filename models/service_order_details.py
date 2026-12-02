# -*- coding: utf-8 -*-
from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base, utc_now


class TestStatus:
    PASSED = "PASSED"
    FAILED = "FAILED"
    NOT_APPLICABLE = "NOT_APPLICABLE"

    LABELS = {
        PASSED: "Aprovado",
        FAILED: "Reprovado",
        NOT_APPLICABLE: "Não aplicável",
    }


class ServiceOrderDiagnosis(Base):
    __tablename__ = "service_order_diagnoses"

    id: Mapped[int] = mapped_column(primary_key=True)

    service_order_id: Mapped[int] = mapped_column(
        ForeignKey("service_orders.id", ondelete="RESTRICT"),
        nullable=False,
    )

    diagnosis: Mapped[str] = mapped_column(Text, nullable=False)
    findings: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendation: Mapped[str | None] = mapped_column(Text, nullable=True)

    diagnosed_by: Mapped[str] = mapped_column(
        String(100),
        default="Administrador",
        nullable=False,
    )

    diagnosed_at: Mapped[DateTime] = mapped_column(
        DateTime,
        default=utc_now,
        nullable=False,
    )

    __table_args__ = (
        Index("ix_diagnosis_service_order", "service_order_id"),
    )


class ServiceProcedure(Base):
    __tablename__ = "service_order_procedures"

    id: Mapped[int] = mapped_column(primary_key=True)

    service_order_id: Mapped[int] = mapped_column(
        ForeignKey("service_orders.id", ondelete="RESTRICT"),
        nullable=False,
    )

    procedure_type: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(Text, nullable=False)
    result: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    performed_by: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    performed_at: Mapped[DateTime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    __table_args__ = (
        Index("ix_procedure_service_order", "service_order_id"),
    )


class ServiceTest(Base):
    __tablename__ = "service_order_tests"

    id: Mapped[int] = mapped_column(primary_key=True)

    service_order_id: Mapped[int] = mapped_column(
        ForeignKey("service_orders.id", ondelete="RESTRICT"),
        nullable=False,
    )

    test_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    expected_result: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    actual_result: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=TestStatus.NOT_APPLICABLE,
    )

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    tested_by: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    tested_at: Mapped[DateTime] = mapped_column(
        DateTime,
        default=utc_now,
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('PASSED', 'FAILED', 'NOT_APPLICABLE')",
            name="ck_service_test_status",
        ),
        Index("ix_test_service_order", "service_order_id"),
    )
