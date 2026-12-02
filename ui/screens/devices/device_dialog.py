# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QLabel,
    QComboBox,
    QDialogButtonBox,
    QMessageBox,
)

from services.customer_service import CustomerService


class DeviceDialog(QDialog):

    def __init__(self, device=None, parent=None):
        super().__init__(parent)

        self.device = device

        self.setWindowTitle(
            "Editar equipamento"
            if device
            else "Novo equipamento"
        )

        self.setMinimumSize(520, 620)

        self.customer_service = CustomerService()

        self.setup_ui()
        self.load_customers()

        if device:
            self.load_device()

    # ======================================================
    # INTERFACE
    # ======================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(12)

        title = QLabel("Dados do equipamento")

        title.setStyleSheet(
            "font-size: 20px;"
            "font-weight: bold;"
            "color: #102B45;"
        )

        subtitle = QLabel(
            "Informe os dados técnicos e identifique o proprietário."
        )

        subtitle.setStyleSheet(
            "color: #718096;"
            "font-size: 12px;"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        form = QFormLayout()
        form.setSpacing(10)

        # Cliente
        self.customer_combo = QComboBox()
        self.customer_combo.setMinimumHeight(35)

        # Tipo
        self.category_combo = QComboBox()

        self.category_combo.addItems([
            "Notebook",
            "Desktop",
            "All-in-One",
            "Workstation",
            "Outro"
        ])

        # Fabricante
        self.manufacturer_input = QLineEdit()
        self.manufacturer_input.setPlaceholderText(
            "Ex.: Dell, Lenovo, HP, ASUS..."
        )

        # Modelo
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText(
            "Ex.: Inspiron 15"
        )

        # Número de série
        self.serial_input = QLineEdit()
        self.serial_input.setPlaceholderText(
            "Número de série do equipamento"
        )

        # Componentes
        self.processor_input = QLineEdit()
        self.processor_input.setPlaceholderText(
            "Ex.: Intel Core i5"
        )

        self.ram_input = QLineEdit()
        self.ram_input.setPlaceholderText(
            "Ex.: 8 GB DDR4"
        )

        self.storage_input = QLineEdit()
        self.storage_input.setPlaceholderText(
            "Ex.: SSD 256 GB"
        )

        self.os_input = QLineEdit()
        self.os_input.setPlaceholderText(
            "Ex.: Windows 11"
        )

        # Condição física
        self.condition_input = QTextEdit()
        self.condition_input.setPlaceholderText(
            "Descreva riscos, avarias e estado geral..."
        )
        self.condition_input.setMaximumHeight(65)

        # Acessórios
        self.accessories_input = QLineEdit()
        self.accessories_input.setPlaceholderText(
            "Ex.: Carregador, mochila..."
        )

        # Observações
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText(
        "Registre informações adicionais sobre o equipamento "
        "que possam ser úteis em futuros atendimentos."        )
        self.notes_input.setMaximumHeight(65)

        form.addRow("Cliente *", self.customer_combo)
        form.addRow("Tipo *", self.category_combo)
        form.addRow("Fabricante", self.manufacturer_input)
        form.addRow("Modelo", self.model_input)
        form.addRow("Número de série", self.serial_input)
        form.addRow("Processador", self.processor_input)
        form.addRow("Memória RAM", self.ram_input)
        form.addRow("Armazenamento", self.storage_input)
        form.addRow("Sistema operacional", self.os_input)
        form.addRow("Estado físico", self.condition_input)
        form.addRow("Acessórios recebidos", self.accessories_input)
        form.addRow("Observações Gerais", self.notes_input)

        main_layout.addLayout(form)

        # Aviso
        warning = QLabel(
            "Confira as informações do equipamento e seu estado "
            "físico no momento do recebimento."
        )

        warning.setWordWrap(True)

        warning.setStyleSheet(
            "background-color: #EFF6FF;"
            "color: #365B78;"
            "padding: 9px;"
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
        ).setText("Salvar")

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

        self.customer_combo.clear()

        customers = self.customer_service.list_customers(
            include_inactive=True
        )

        for customer in customers:

            label = customer["full_name"]

            if not customer["is_active"]:
                label += " (Inativo)"

            self.customer_combo.addItem(
                label,
                customer["id"]
            )

        if not customers:
            self.customer_combo.addItem(
                "Nenhum cliente cadastrado",
                None
            )

    # ======================================================
    # CARREGAR EQUIPAMENTO PARA EDIÇÃO
    # ======================================================

    def load_device(self):

        self.category_combo.setCurrentText(
            self.device["category"]
        )

        self.manufacturer_input.setText(
            self.device["manufacturer"]
        )

        self.model_input.setText(
            self.device["model"]
        )

        self.serial_input.setText(
            self.device["serial_number"]
        )

        self.processor_input.setText(
            self.device["processor"]
        )

        self.ram_input.setText(
            self.device["ram"]
        )

        self.storage_input.setText(
            self.device["storage"]
        )

        self.os_input.setText(
            self.device["operating_system"]
        )

        self.condition_input.setPlainText(
            self.device["physical_condition"]
        )

        self.accessories_input.setText(
            self.device["accessories_received"]
        )

        self.notes_input.setPlainText(
            self.device["notes"]
        )

        index = self.customer_combo.findData(
            self.device["customer_id"]
        )

        if index >= 0:
            self.customer_combo.setCurrentIndex(index)

    # ======================================================
    # VALIDAÇÃO DO FORMULÁRIO
    # ======================================================

    def validate_and_accept(self):

        if self.customer_combo.currentData() is None:

            QMessageBox.warning(
                self,
                "Cliente obrigatório",
                "Cadastre um cliente antes de registrar o equipamento."
            )

            return

        if not self.category_combo.currentText().strip():

            QMessageBox.warning(
                self,
                "Tipo obrigatório",
                "Selecione o tipo do equipamento."
            )

            return

        self.accept()

    # ======================================================
    # RETORNAR DADOS
    # ======================================================

    def get_data(self):

        return {
            "customer_id": self.customer_combo.currentData(),
            "category": self.category_combo.currentText(),
            "manufacturer": self.manufacturer_input.text(),
            "model": self.model_input.text(),
            "serial_number": self.serial_input.text(),
            "processor": self.processor_input.text(),
            "ram": self.ram_input.text(),
            "storage": self.storage_input.text(),
            "operating_system": self.os_input.text(),
            "physical_condition": (
                self.condition_input.toPlainText()
            ),
            "accessories_received": (
                self.accessories_input.text()
            ),
            "notes": self.notes_input.toPlainText(),
        }
