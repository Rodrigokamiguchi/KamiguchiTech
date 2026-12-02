# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QComboBox,
    QTextEdit,
    QLabel,
    QDialogButtonBox,
    QMessageBox,
)

from services.customer_service import CustomerService
from services.device_service import DeviceService


class ServiceOrderDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Nova Ordem de Serviço")
        self.setMinimumSize(540, 560)

        self.customer_service = CustomerService()
        self.device_service = DeviceService()

        self.setup_ui()
        self.load_customers()

    # ======================================================
    # INTERFACE
    # ======================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(14)

        title = QLabel("Abertura de Ordem de Serviço")

        title.setStyleSheet(
            "font-size: 20px;"
            "font-weight: bold;"
            "color: #102B45;"
        )

        subtitle = QLabel(
            "Registre o recebimento do equipamento e "
            "as informações iniciais do atendimento."
        )

        subtitle.setWordWrap(True)

        subtitle.setStyleSheet(
            "color: #718096;"
            "font-size: 12px;"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        form = QFormLayout()
        form.setSpacing(12)

        # Cliente
        self.customer_combo = QComboBox()
        self.customer_combo.setMinimumHeight(36)

        self.customer_combo.currentIndexChanged.connect(
            self.load_devices
        )

        # Equipamento
        self.device_combo = QComboBox()
        self.device_combo.setMinimumHeight(36)

        # Problema relatado
        self.problem_input = QTextEdit()

        self.problem_input.setPlaceholderText(
            "Descreva o problema informado pelo cliente..."
        )

        self.problem_input.setMaximumHeight(95)

        # Estado físico
        self.condition_input = QTextEdit()

        self.condition_input.setPlaceholderText(
            "Descreva o estado físico do equipamento no recebimento..."
        )

        self.condition_input.setMaximumHeight(70)

        # Acessórios
        self.accessories_input = QTextEdit()

        self.accessories_input.setPlaceholderText(
            "Ex.: Carregador, mouse, mochila..."
        )

        self.accessories_input.setMaximumHeight(65)

        # Observações
        self.notes_input = QTextEdit()

        self.notes_input.setPlaceholderText(
            "Informações adicionais sobre o recebimento..."
        )

        self.notes_input.setMaximumHeight(65)

        form.addRow("Cliente *", self.customer_combo)
        form.addRow("Equipamento *", self.device_combo)
        form.addRow("Problema informado *", self.problem_input)
        form.addRow("Estado físico", self.condition_input)
        form.addRow("Acessórios recebidos", self.accessories_input)
        form.addRow("Observações", self.notes_input)

        main_layout.addLayout(form)

        # Aviso
        warning = QLabel(
            "Confira os dados do cliente e equipamento antes "
            "de abrir a ordem de serviço."
        )

        warning.setWordWrap(True)

        warning.setStyleSheet(
            "background-color: #EFF6FF;"
            "color: #365B78;"
            "padding: 10px;"
            "border-radius: 6px;"
            "font-size: 11px;"
        )

        main_layout.addWidget(warning)

        # Botões
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.button(
            QDialogButtonBox.StandardButton.Save
        ).setText("Abrir ordem de serviço")

        buttons.button(
            QDialogButtonBox.StandardButton.Cancel
        ).setText("Cancelar")

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        main_layout.addWidget(buttons)

    # ======================================================
    # CARREGAR CLIENTES
    # ======================================================

    def load_customers(self):

        self.customer_combo.blockSignals(True)
        self.customer_combo.clear()

        try:

            customers = self.customer_service.list_customers(
                include_inactive=False
            )

            for customer in customers:

                self.customer_combo.addItem(
                    customer["full_name"],
                    customer["id"]
                )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao carregar clientes",
                str(error)
            )

        finally:
            self.customer_combo.blockSignals(False)

        self.load_devices()

    # ======================================================
    # CARREGAR EQUIPAMENTOS DO CLIENTE SELECIONADO
    # ======================================================

    def load_devices(self):

        self.device_combo.clear()

        customer_id = self.customer_combo.currentData()

        if customer_id is None:

            self.device_combo.addItem(
                "Nenhum cliente disponível",
                None
            )

            return

        try:

            devices = self.device_service.list_devices(
                include_inactive=False
            )

            customer_devices = [
                device for device in devices
                if device["customer_id"] == customer_id
            ]

            for device in customer_devices:

                description = (
                    f"{device['manufacturer']} "
                    f"{device['model']} "
                    f"({device['category']})"
                ).strip()

                self.device_combo.addItem(
                    description,
                    device["id"]
                )

            if not customer_devices:

                self.device_combo.addItem(
                    "Este cliente não possui equipamentos cadastrados",
                    None
                )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao carregar equipamentos",
                str(error)
            )

    # ======================================================
    # VALIDAR FORMULÁRIO
    # ======================================================

    def validate_and_accept(self):

        customer_id = self.customer_combo.currentData()
        device_id = self.device_combo.currentData()

        if customer_id is None:

            QMessageBox.warning(
                self,
                "Cliente obrigatório",
                "Selecione um cliente ativo."
            )

            return

        if device_id is None:

            QMessageBox.warning(
                self,
                "Equipamento obrigatório",
                "Selecione um equipamento cadastrado para este cliente."
            )

            return

        if not self.problem_input.toPlainText().strip():

            QMessageBox.warning(
                self,
                "Problema obrigatório",
                "Informe o problema relatado pelo cliente."
            )

            return

        self.accept()

    # ======================================================
    # RETORNAR DADOS DO FORMULÁRIO
    # ======================================================

    def get_data(self):

        return {
            "customer_id": self.customer_combo.currentData(),

            "device_id": self.device_combo.currentData(),

            "reported_problem": (
                self.problem_input.toPlainText()
            ),

            "physical_condition": (
                self.condition_input.toPlainText()
            ),

            "accessories_received": (
                self.accessories_input.toPlainText()
            ),

            "intake_notes": (
                self.notes_input.toPlainText()
            ),

            "changed_by": "Administrador",
        }
