# -*- coding: utf-8 -*-
from sqlalchemy import select, or_

from core.database import SessionLocal
from models.customer import Customer
from models.device import Device


class DeviceValidationError(ValueError):
    """Erro de validação do equipamento."""
    pass


class DeviceNotFoundError(Exception):
    """Equipamento não encontrado."""
    pass


class DeviceService:
    """
    Serviço responsável pelo gerenciamento dos equipamentos.
    """

    @staticmethod
    def validate_device(
        customer_id,
        category,
        manufacturer=None,
        model=None,
        serial_number=None,
        processor=None,
        ram=None,
        storage=None,
        operating_system=None,
        physical_condition=None,
        accessories_received=None,
        notes=None
    ):

        try:
            customer_id = int(customer_id)
        except (TypeError, ValueError):
            raise DeviceValidationError(
                "Selecione um cliente válido."
            )

        if customer_id <= 0:
            raise DeviceValidationError(
                "Selecione um cliente."
            )

        category = (category or "").strip()
        manufacturer = (manufacturer or "").strip() or None
        model = (model or "").strip() or None
        serial_number = (serial_number or "").strip() or None
        processor = (processor or "").strip() or None
        ram = (ram or "").strip() or None
        storage = (storage or "").strip() or None
        operating_system = (
            operating_system or ""
        ).strip() or None

        physical_condition = (
            physical_condition or ""
        ).strip() or None

        accessories_received = (
            accessories_received or ""
        ).strip() or None

        notes = (notes or "").strip() or None

        if not category:
            raise DeviceValidationError(
                "O tipo do equipamento é obrigatório."
            )

        if len(category) > 50:
            raise DeviceValidationError(
                "O tipo do equipamento ultrapassa o limite."
            )

        limits = {
            "manufacturer": (manufacturer, 100),
            "model": (model, 150),
            "serial_number": (serial_number, 150),
            "processor": (processor, 150),
            "ram": (ram, 50),
            "storage": (storage, 100),
            "operating_system": (operating_system, 100),
        }

        for field, (value, limit) in limits.items():
            if value and len(value) > limit:
                raise DeviceValidationError(
                    f"O campo {field} permite no máximo "
                    f"{limit} caracteres."
                )

        return {
            "customer_id": customer_id,
            "category": category,
            "manufacturer": manufacturer,
            "model": model,
            "serial_number": serial_number,
            "processor": processor,
            "ram": ram,
            "storage": storage,
            "operating_system": operating_system,
            "physical_condition": physical_condition,
            "accessories_received": accessories_received,
            "notes": notes,
        }

    # ======================================================
    # LISTAR E PESQUISAR EQUIPAMENTOS
    # ======================================================

    def list_devices(
        self,
        search="",
        include_inactive=False
    ):

        with SessionLocal() as session:

            statement = (
                select(Device, Customer.full_name)
                .join(
                    Customer,
                    Device.customer_id == Customer.id
                )
            )

            if not include_inactive:
                statement = statement.where(
                    Device.is_active.is_(True)
                )

            search = (search or "").strip()

            if search:

                pattern = f"%{search}%"

                statement = statement.where(
                    or_(
                        Device.category.ilike(pattern),
                        Device.manufacturer.ilike(pattern),
                        Device.model.ilike(pattern),
                        Device.serial_number.ilike(pattern),
                        Customer.full_name.ilike(pattern)
                    )
                )

            statement = statement.order_by(
                Device.id.desc()
            )

            results = session.execute(statement).all()

            return [
                {
                    "id": device.id,
                    "customer_id": device.customer_id,
                    "customer_name": customer_name,
                    "category": device.category,
                    "manufacturer": device.manufacturer or "",
                    "model": device.model or "",
                    "serial_number": device.serial_number or "",
                    "processor": device.processor or "",
                    "ram": device.ram or "",
                    "storage": device.storage or "",
                    "operating_system": device.operating_system or "",
                    "physical_condition": device.physical_condition or "",
                    "accessories_received": (
                        device.accessories_received or ""
                    ),
                    "notes": device.notes or "",
                    "is_active": device.is_active,
                }
                for device, customer_name in results
            ]

    # ======================================================
    # CONSULTAR EQUIPAMENTO
    # ======================================================

    def get_by_id(self, device_id):

        with SessionLocal() as session:

            result = session.execute(
                select(Device, Customer.full_name)
                .join(
                    Customer,
                    Device.customer_id == Customer.id
                )
                .where(Device.id == device_id)
            ).first()

            if result is None:
                raise DeviceNotFoundError(
                    "Equipamento não encontrado."
                )

            device, customer_name = result

            return {
                "id": device.id,
                "customer_id": device.customer_id,
                "customer_name": customer_name,
                "category": device.category,
                "manufacturer": device.manufacturer or "",
                "model": device.model or "",
                "serial_number": device.serial_number or "",
                "processor": device.processor or "",
                "ram": device.ram or "",
                "storage": device.storage or "",
                "operating_system": device.operating_system or "",
                "physical_condition": device.physical_condition or "",
                "accessories_received": (
                    device.accessories_received or ""
                ),
                "notes": device.notes or "",
                "is_active": device.is_active,
            }

    # ======================================================
    # CADASTRAR OU EDITAR EQUIPAMENTO
    # ======================================================

    def save(
        self,
        customer_id,
        category,
        manufacturer=None,
        model=None,
        serial_number=None,
        processor=None,
        ram=None,
        storage=None,
        operating_system=None,
        physical_condition=None,
        accessories_received=None,
        notes=None,
        device_id=None
    ):

        data = self.validate_device(
            customer_id=customer_id,
            category=category,
            manufacturer=manufacturer,
            model=model,
            serial_number=serial_number,
            processor=processor,
            ram=ram,
            storage=storage,
            operating_system=operating_system,
            physical_condition=physical_condition,
            accessories_received=accessories_received,
            notes=notes
        )

        with SessionLocal.begin() as session:

            customer = session.get(
                Customer,
                data["customer_id"]
            )

            if customer is None:
                raise DeviceValidationError(
                    "O cliente selecionado não existe."
                )

            if device_id is not None:

                device = session.get(
                    Device,
                    device_id
                )

                if device is None:
                    raise DeviceNotFoundError(
                        "Equipamento não encontrado."
                    )

            else:

                device = Device()
                session.add(device)

            for field, value in data.items():
                setattr(device, field, value)

            session.flush()

            saved_id = device.id

        return saved_id

    # ======================================================
    # INATIVAR / REATIVAR EQUIPAMENTO
    # ======================================================

    def set_active(self, device_id, active):

        with SessionLocal.begin() as session:

            device = session.get(
                Device,
                device_id
            )

            if device is None:
                raise DeviceNotFoundError(
                    "Equipamento não encontrado."
                )

            device.is_active = bool(active)

        return True
