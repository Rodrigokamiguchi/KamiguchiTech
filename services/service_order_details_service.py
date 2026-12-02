# -*- coding: utf-8 -*-
from core.database import SessionLocal

from models.service_order import ServiceOrder, OrderStatus
from sqlalchemy import text
from models.service_order_details import (
    ServiceOrderDiagnosis,
    ServiceProcedure,
    ServiceTest,
    TestStatus,
)


class TechnicalRecordError(Exception):
    """Erro geral nos registros técnicos."""


class ServiceOrderNotFoundError(TechnicalRecordError):
    """Ordem de serviço não encontrada."""


class TechnicalRecordNotFoundError(TechnicalRecordError):
    """Registro técnico não encontrado."""


class TechnicalRecordValidationError(TechnicalRecordError):
    """Dados técnicos inválidos."""


class ServiceOrderDetailsService:

    VALID_TEST_STATUSES = {
        TestStatus.PASSED,
        TestStatus.FAILED,
        TestStatus.NOT_APPLICABLE,
    }

    def _validate_order(self, session, service_order_id):
        order = session.get(ServiceOrder, service_order_id)

        if not order:
            raise ServiceOrderNotFoundError(
                "Ordem de serviço não encontrada."
            )

        return order

    def _validate_writable_order(self, session, service_order_id):
        order = self._validate_order(session, service_order_id)
        if order.status in OrderStatus.CLOSED:
            raise TechnicalRecordValidationError(
                "Ordem de serviço encerrada. Reabra a OS para alterar registros técnicos."
            )
        return order

    def _validate_required_text(self, value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise TechnicalRecordValidationError(
                f"O campo '{field_name}' é obrigatório."
            )

        return value.strip()

    # ==========================================
    # DIAGNÓSTICOS
    # ==========================================

    def create_diagnosis(
        self,
        service_order_id,
        diagnosis,
        findings=None,
        recommendation=None,
        diagnosed_by="Administrador",
    ):
        diagnosis = self._validate_required_text(
            diagnosis, "diagnóstico"
        )

        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            self._validate_writable_order(session, service_order_id)

            record = ServiceOrderDiagnosis(
                service_order_id=service_order_id,
                diagnosis=diagnosis,
                findings=findings,
                recommendation=recommendation,
                diagnosed_by=diagnosed_by,
            )

            session.add(record)
            session.commit()
            session.refresh(record)

            return record

    def list_diagnoses(self, service_order_id):
        with SessionLocal() as session:
            self._validate_order(session, service_order_id)

            return (
                session.query(ServiceOrderDiagnosis)
                .filter_by(service_order_id=service_order_id)
                .order_by(ServiceOrderDiagnosis.diagnosed_at.desc())
                .all()
            )

    def update_diagnosis(self, diagnosis_id, **data):
        allowed_fields = {
            "diagnosis",
            "findings",
            "recommendation",
            "diagnosed_by",
        }

        if not data or not set(data).issubset(allowed_fields):
            raise TechnicalRecordValidationError(
                "Campos inválidos para atualização do diagnóstico."
            )

        if "diagnosis" in data:
            data["diagnosis"] = self._validate_required_text(
                data["diagnosis"], "diagnóstico"
            )

        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            record = session.get(ServiceOrderDiagnosis, diagnosis_id)

            if not record:
                raise TechnicalRecordNotFoundError(
                    "Diagnóstico não encontrado."
                )

            self._validate_writable_order(session, record.service_order_id)

            for field, value in data.items():
                setattr(record, field, value)

            session.commit()
            session.refresh(record)

            return record

    def delete_diagnosis(self, diagnosis_id):
        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            record = session.get(ServiceOrderDiagnosis, diagnosis_id)

            if not record:
                raise TechnicalRecordNotFoundError(
                    "Diagnóstico não encontrado."
                )

            self._validate_writable_order(session, record.service_order_id)
            session.delete(record)
            session.commit()

    # ==========================================
    # PROCEDIMENTOS
    # ==========================================

    def create_procedure(
        self,
        service_order_id,
        procedure_type,
        description,
        result=None,
        notes=None,
        performed_by=None,
        performed_at=None,
    ):
        procedure_type = self._validate_required_text(
            procedure_type, "tipo de procedimento"
        )

        description = self._validate_required_text(
            description, "descrição do procedimento"
        )

        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            self._validate_writable_order(session, service_order_id)

            record = ServiceProcedure(
                service_order_id=service_order_id,
                procedure_type=procedure_type,
                description=description,
                result=result,
                notes=notes,
                performed_by=performed_by,
                performed_at=performed_at,
            )

            session.add(record)
            session.commit()
            session.refresh(record)

            return record

    def list_procedures(self, service_order_id):
        with SessionLocal() as session:
            self._validate_order(session, service_order_id)

            return (
                session.query(ServiceProcedure)
                .filter_by(service_order_id=service_order_id)
                .order_by(ServiceProcedure.id.desc())
                .all()
            )

    def update_procedure(self, procedure_id, **data):
        allowed_fields = {
            "procedure_type",
            "description",
            "result",
            "notes",
            "performed_by",
            "performed_at",
        }

        if not data or not set(data).issubset(allowed_fields):
            raise TechnicalRecordValidationError(
                "Campos inválidos para atualização do procedimento."
            )

        if "procedure_type" in data:
            data["procedure_type"] = self._validate_required_text(
                data["procedure_type"], "tipo de procedimento"
            )

        if "description" in data:
            data["description"] = self._validate_required_text(
                data["description"], "descrição do procedimento"
            )

        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            record = session.get(ServiceProcedure, procedure_id)

            if not record:
                raise TechnicalRecordNotFoundError(
                    "Procedimento não encontrado."
                )

            self._validate_writable_order(session, record.service_order_id)

            for field, value in data.items():
                setattr(record, field, value)

            session.commit()
            session.refresh(record)

            return record

    def delete_procedure(self, procedure_id):
        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            record = session.get(ServiceProcedure, procedure_id)

            if not record:
                raise TechnicalRecordNotFoundError(
                    "Procedimento não encontrado."
                )

            self._validate_writable_order(session, record.service_order_id)
            session.delete(record)
            session.commit()

    # ==========================================
    # TESTES TÉCNICOS
    # ==========================================

    def create_test(
        self,
        service_order_id,
        test_name,
        expected_result=None,
        actual_result=None,
        status=TestStatus.NOT_APPLICABLE,
        notes=None,
        tested_by=None,
    ):
        test_name = self._validate_required_text(
            test_name, "nome do teste"
        )

        if status not in self.VALID_TEST_STATUSES:
            raise TechnicalRecordValidationError(
                "Status de teste inválido."
            )

        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            self._validate_writable_order(session, service_order_id)

            record = ServiceTest(
                service_order_id=service_order_id,
                test_name=test_name,
                expected_result=expected_result,
                actual_result=actual_result,
                status=status,
                notes=notes,
                tested_by=tested_by,
            )

            session.add(record)
            session.commit()
            session.refresh(record)

            return record

    def list_tests(self, service_order_id):
        with SessionLocal() as session:
            self._validate_order(session, service_order_id)

            return (
                session.query(ServiceTest)
                .filter_by(service_order_id=service_order_id)
                .order_by(ServiceTest.tested_at.desc())
                .all()
            )

    def update_test(self, test_id, **data):
        allowed_fields = {
            "test_name",
            "expected_result",
            "actual_result",
            "status",
            "notes",
            "tested_by",
        }

        if not data or not set(data).issubset(allowed_fields):
            raise TechnicalRecordValidationError(
                "Campos inválidos para atualização do teste."
            )

        if "test_name" in data:
            data["test_name"] = self._validate_required_text(
                data["test_name"], "nome do teste"
            )

        if (
            "status" in data
            and data["status"] not in self.VALID_TEST_STATUSES
        ):
            raise TechnicalRecordValidationError(
                "Status de teste inválido."
            )

        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            record = session.get(ServiceTest, test_id)

            if not record:
                raise TechnicalRecordNotFoundError(
                    "Teste técnico não encontrado."
                )

            self._validate_writable_order(session, record.service_order_id)

            for field, value in data.items():
                setattr(record, field, value)

            session.commit()
            session.refresh(record)

            return record

    def delete_test(self, test_id):
        with SessionLocal() as session:
            session.execute(text("BEGIN IMMEDIATE"))
            record = session.get(ServiceTest, test_id)

            if not record:
                raise TechnicalRecordNotFoundError(
                    "Teste técnico não encontrado."
                )

            self._validate_writable_order(session, record.service_order_id)
            session.delete(record)
            session.commit()
