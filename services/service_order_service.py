# -*- coding: utf-8 -*-
from datetime import date, datetime

from sqlalchemy import select, or_

from core.database import SessionLocal

from models.customer import Customer
from models.device import Device

from models.service_order import (
    ServiceOrder,
    ServiceOrderStatusHistory,
    OrderStatus,
)


# ==========================================================
# EXCEÇÕES
# ==========================================================

class ServiceOrderValidationError(ValueError):
    """Erro de validação da ordem de serviço."""
    pass


class ServiceOrderNotFoundError(Exception):
    """Ordem de serviço não encontrada."""
    pass


class InvalidStatusTransitionError(Exception):
    """Transição de status não permitida."""
    pass


# ==========================================================
# SERVIÇO DE ORDENS DE SERVIÇO
# ==========================================================

class ServiceOrderService:
    """
    Gerencia a criação, consulta e atualização
    das ordens de serviço.
    """

    # ------------------------------------------------------
    # TRANSIÇÕES PERMITIDAS
    # ------------------------------------------------------

    ALLOWED_TRANSITIONS = {
        status: set(OrderStatus.ALL) - {status} - (
            OrderStatus.CLOSED if status in OrderStatus.CLOSED else set()
        )
        for status in OrderStatus.ALL
    }

    # ======================================================
    # VALIDAÇÃO DOS DADOS
    # ======================================================

    @staticmethod
    def validate_order(
        customer_id,
        device_id,
        reported_problem,
    ):

        try:
            customer_id = int(customer_id)
            device_id = int(device_id)

        except (TypeError, ValueError):
            raise ServiceOrderValidationError(
                "Selecione um cliente e equipamento válidos."
            )

        if customer_id <= 0 or device_id <= 0:
            raise ServiceOrderValidationError(
                "Cliente e equipamento são obrigatórios."
            )

        reported_problem = (
            reported_problem or ""
        ).strip()

        if not reported_problem:
            raise ServiceOrderValidationError(
                "Descreva o problema informado pelo cliente."
            )

        return (
            customer_id,
            device_id,
            reported_problem,
        )

    # ======================================================
    # ABRIR NOVA ORDEM DE SERVIÇO
    # ======================================================

    def create_order(
        self,
        customer_id,
        device_id,
        reported_problem,
        physical_condition=None,
        accessories_received=None,
        intake_notes=None,
        expected_completion_date=None,
        changed_by="Administrador",
    ):

        (
            customer_id,
            device_id,
            reported_problem,
        ) = self.validate_order(
            customer_id,
            device_id,
            reported_problem,
        )

        physical_condition = (
            physical_condition or ""
        ).strip() or None

        accessories_received = (
            accessories_received or ""
        ).strip() or None

        intake_notes = (
            intake_notes or ""
        ).strip() or None

        if (
            expected_completion_date is not None
            and (
                not isinstance(expected_completion_date, date)
                or isinstance(expected_completion_date, type(
                    __import__("datetime").datetime.now()
                ))
            )
        ):
            raise ServiceOrderValidationError(
                "A previsão de conclusão deve ser uma data válida."
            )

        with SessionLocal.begin() as session:

            # Verificar cliente
            customer = session.get(
                Customer,
                customer_id
            )

            if customer is None:
                raise ServiceOrderValidationError(
                    "Cliente não encontrado."
                )

            if not customer.is_active:
                raise ServiceOrderValidationError(
                    "Não é permitido abrir uma OS para cliente inativo."
                )

            # Verificar equipamento
            device = session.get(
                Device,
                device_id
            )

            if device is None:
                raise ServiceOrderValidationError(
                    "Equipamento não encontrado."
                )

            if not device.is_active:
                raise ServiceOrderValidationError(
                    "Não é permitido abrir uma OS para equipamento inativo."
                )

            # Verificar propriedade do equipamento
            if device.customer_id != customer_id:
                raise ServiceOrderValidationError(
                    "O equipamento selecionado não pertence "
                    "ao cliente informado."
                )

            # Criar ordem
            order = ServiceOrder(
                customer_id=customer_id,
                device_id=device_id,
                reported_problem=reported_problem,
                physical_condition=physical_condition,
                accessories_received=accessories_received,
                intake_notes=intake_notes,
                expected_completion_date=expected_completion_date,
            )

            session.add(order)
            session.flush()

            # Gerar código definitivo
            year = date.today().year

            order_code = (
                f"KT-{year}-{order.id:04d}"
            )

            order.order_code = order_code

            # Registrar primeiro status
            history = ServiceOrderStatusHistory(
                service_order_id=order.id,
                previous_status=None,
                new_status=OrderStatus.RECEIVED,
                reason="Abertura da ordem de serviço.",
                changed_by=changed_by,
            )

            session.add(history)

            order_id = order.id
            protocol = order.protocol

        return {
            "id": order_id,
            "order_code": order_code,
            "protocol": protocol,
            "status": OrderStatus.RECEIVED,
            "status_label": OrderStatus.LABELS[
                OrderStatus.RECEIVED
            ],
        }

    # ======================================================
    # LISTAR ORDENS DE SERVIÇO
    # ======================================================

    def list_orders(
        self,
        search="",
        status=None,
        include_closed=True,
    ):

        with SessionLocal() as session:

            statement = (
                select(
                    ServiceOrder,
                    Customer.full_name,
                    Device.category,
                    Device.manufacturer,
                    Device.model,
                )
                .join(
                    Customer,
                    ServiceOrder.customer_id == Customer.id
                )
                .join(
                    Device,
                    ServiceOrder.device_id == Device.id
                )
            )

            if status:
                if status not in OrderStatus.ALL:
                    raise ServiceOrderValidationError(
                        "Status de ordem de serviço inválido."
                    )

                statement = statement.where(
                    ServiceOrder.status == status
                )

            if not include_closed:
                statement = statement.where(
                    ServiceOrder.status.notin_([
                        OrderStatus.DELIVERED,
                        OrderStatus.CANCELED,
                    ])
                )

            search = (search or "").strip()

            if search and not search.upper().startswith("KTECH"):

                pattern = f"%{search}%"

                statement = statement.where(
                    or_(
                        ServiceOrder.order_code.ilike(pattern),
                        Customer.full_name.ilike(pattern),
                        Device.model.ilike(pattern),
                        Device.serial_number.ilike(pattern),
                        ServiceOrder.reported_problem.ilike(pattern),
                    )
                )

            statement = statement.order_by(
                ServiceOrder.id.desc()
            )

            results = session.execute(
                statement
            ).all()

            return [
                {
                    "id": order.id,
                    "order_code": order.order_code,
                    "protocol": order.protocol,
                    "customer_id": order.customer_id,
                    "customer_name": customer_name,
                    "device_id": order.device_id,
                    "device_category": category,
                    "device_manufacturer": manufacturer or "",
                    "device_model": model or "",
                    "reported_problem": order.reported_problem,
                    "status": order.status,
                    "status_label": OrderStatus.LABELS.get(
                        order.status,
                        order.status
                    ),
                    "received_at": order.received_at,
                    "expected_completion_date": (
                        order.expected_completion_date
                    ),
                    "delivered_at": order.delivered_at,
                }
                for (
                    order,
                    customer_name,
                    category,
                    manufacturer,
                    model,
                ) in results
                if not search.upper().startswith("KTECH") or search.casefold() in order.protocol.casefold()
            ]

    # ======================================================
    # CONSULTAR UMA ORDEM DE SERVIÇO
    # ======================================================

    def get_by_id(self, order_id):

        with SessionLocal() as session:

            order = session.get(
                ServiceOrder,
                order_id
            )

            if order is None:
                raise ServiceOrderNotFoundError(
                    "Ordem de serviço não encontrada."
                )

            customer = session.get(
                Customer,
                order.customer_id
            )

            device = session.get(
                Device,
                order.device_id
            )

            return {
                "id": order.id,
                "order_code": order.order_code,
                    "protocol": order.protocol,
                "customer_id": order.customer_id,
                "customer_name": customer.full_name,
                "device_id": order.device_id,
                "device_category": device.category,
                "device_manufacturer": device.manufacturer or "",
                "device_model": device.model or "",
                "reported_problem": order.reported_problem,
                "physical_condition": order.physical_condition or "",
                "accessories_received": (
                    order.accessories_received or ""
                ),
                "intake_notes": order.intake_notes or "",
                "status": order.status,
                "status_label": OrderStatus.LABELS.get(
                    order.status,
                    order.status
                ),
                "received_at": order.received_at,
                "expected_completion_date": (
                    order.expected_completion_date
                ),
                "delivered_at": order.delivered_at,
                "canceled_at": order.canceled_at,
            }

    # ======================================================
    # CONSULTAR HISTÓRICO DE STATUS
    # ======================================================

    def get_status_history(self, order_id):

        with SessionLocal() as session:

            order = session.get(
                ServiceOrder,
                order_id
            )

            if order is None:
                raise ServiceOrderNotFoundError(
                    "Ordem de serviço não encontrada."
                )

            history = session.scalars(
                select(ServiceOrderStatusHistory)
                .where(
                    ServiceOrderStatusHistory.service_order_id
                    == order_id
                )
                .order_by(
                    ServiceOrderStatusHistory.changed_at.asc(),
                    ServiceOrderStatusHistory.id.asc()
                )
            ).all()

            return [
                {
                    "previous_status": item.previous_status,
                    "new_status": item.new_status,
                    "new_status_label": OrderStatus.LABELS.get(
                        item.new_status,
                        item.new_status
                    ),
                    "reason": item.reason or "",
                    "changed_by": item.changed_by or "",
                    "changed_at": item.changed_at,
                }
                for item in history
            ]

    # ======================================================
    # ATUALIZAR STATUS DA ORDEM
    # ======================================================

    def update_status(
        self,
        order_id,
        new_status,
        reason=None,
        changed_by="Administrador",
    ):

        if new_status not in OrderStatus.ALL:
            raise ServiceOrderValidationError(
                "Status informado não é válido."
            )

        reason = (reason or "").strip() or None

        with SessionLocal.begin() as session:

            from sqlalchemy import text
            session.execute(text("BEGIN IMMEDIATE"))
            order = session.get(
                ServiceOrder,
                order_id
            )

            if order is None:
                raise ServiceOrderNotFoundError(
                    "Ordem de serviço não encontrada."
                )

            previous_status = order.status

            if previous_status == new_status:
                return False

            allowed = self.ALLOWED_TRANSITIONS.get(
                previous_status,
                set()
            )

            if new_status not in allowed:
                raise InvalidStatusTransitionError(
                    f"Não é permitido alterar de "
                    f"{OrderStatus.LABELS[previous_status]} "
                    f"para {OrderStatus.LABELS[new_status]}."
                )

            if previous_status in OrderStatus.CLOSED and not reason:
                raise InvalidStatusTransitionError("Informe uma justificativa para reabrir a OS.")

            order.delivered_at = None
            order.canceled_at = None
            order.status = new_status

            if new_status == OrderStatus.DELIVERED:
                from models.base import utc_now
                order.delivered_at = utc_now()

            if new_status == OrderStatus.CANCELED:
                from models.base import utc_now
                order.canceled_at = utc_now()

            history = ServiceOrderStatusHistory(
                service_order_id=order.id,
                previous_status=previous_status,
                new_status=new_status,
                reason=reason,
                changed_by=changed_by,
            )

            session.add(history)

        return True
