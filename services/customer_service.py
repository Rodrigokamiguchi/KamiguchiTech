# -*- coding: utf-8 -*-
import re

from sqlalchemy import select, or_

from core.database import SessionLocal
from models.customer import Customer
from models.device import Device


class CustomerValidationError(ValueError):
    """Erro de validação dos dados do cliente."""
    pass


class CustomerNotFoundError(Exception):
    """Cliente não encontrado."""
    pass


class CustomerService:
    """
    Centraliza as operações de cadastro,
    consulta, edição e inativação de clientes.
    """

    @staticmethod
    def normalize_phone(phone):
        return re.sub(r"\D", "", phone or "")

    @staticmethod
    def validate_customer(full_name, phone, email=None):

        full_name = (full_name or "").strip()
        phone = CustomerService.normalize_phone(phone)
        email = (email or "").strip().lower()

        if not full_name:
            raise CustomerValidationError(
                "O nome do cliente é obrigatório."
            )

        if len(full_name) > 150:
            raise CustomerValidationError(
                "O nome deve ter no máximo 150 caracteres."
            )

        if not phone:
            raise CustomerValidationError(
                "O telefone é obrigatório."
            )

        if not 10 <= len(phone) <= 15:
            raise CustomerValidationError(
                "Informe um telefone válido com DDD."
            )

        if email:
            email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

            if not re.match(email_pattern, email):
                raise CustomerValidationError(
                    "Informe um e-mail válido."
                )

        return full_name, phone, email or None

    def list_customers(self, search="", include_inactive=False):

        with SessionLocal() as session:

            statement = select(Customer)

            if not include_inactive:
                statement = statement.where(
                    Customer.is_active.is_(True)
                )

            search = (search or "").strip()

            if search:
                pattern = f"%{search}%"

                statement = statement.where(
                    or_(
                        Customer.full_name.ilike(pattern),
                        Customer.phone.ilike(pattern),
                        Customer.email.ilike(pattern)
                    )
                )

            statement = statement.order_by(
                Customer.full_name.asc()
            )

            customers = session.scalars(statement).all()

            return [
                {
                    "id": customer.id,
                    "full_name": customer.full_name,
                    "phone": customer.phone,
                    "email": customer.email or "",
                    "address": customer.address or "",
                    "notes": customer.notes or "",
                    "is_active": customer.is_active,
                }
                for customer in customers
            ]

    def get_by_id(self, customer_id):

        with SessionLocal() as session:

            customer = session.get(Customer, customer_id)

            if customer is None:
                raise CustomerNotFoundError(
                    "Cliente não encontrado."
                )

            return {
                "id": customer.id,
                "full_name": customer.full_name,
                "phone": customer.phone,
                "email": customer.email or "",
                "address": customer.address or "",
                "notes": customer.notes or "",
                "is_active": customer.is_active,
            }

    def save(
        self,
        full_name,
        phone,
        email=None,
        address=None,
        notes=None,
        customer_id=None
    ):

        full_name, phone, email = self.validate_customer(
            full_name,
            phone,
            email
        )

        address = (address or "").strip() or None
        notes = (notes or "").strip() or None

        with SessionLocal.begin() as session:

            if customer_id is not None:

                customer = session.get(
                    Customer,
                    customer_id
                )

                if customer is None:
                    raise CustomerNotFoundError(
                        "Cliente não encontrado."
                    )

            else:

                customer = Customer(
                    full_name=full_name,
                    phone=phone
                )

                session.add(customer)

            customer.full_name = full_name
            customer.phone = phone
            customer.email = email
            customer.address = address
            customer.notes = notes

            session.flush()

            saved_id = customer.id

        return saved_id

    def set_active(self, customer_id, active):

        with SessionLocal.begin() as session:

            customer = session.get(
                Customer,
                customer_id
            )

            if customer is None:
                raise CustomerNotFoundError(
                    "Cliente não encontrado."
                )

            customer.is_active = bool(active)

        return True
