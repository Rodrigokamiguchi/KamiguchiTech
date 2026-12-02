# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QLabel,
    QDialogButtonBox,
)


class CustomerDialog(QDialog):

    def __init__(self, customer=None, parent=None):
        super().__init__(parent)

        self.customer = customer

        self.setWindowTitle(
            "Editar cliente"
            if customer
            else "Novo cliente"
        )

        self.setMinimumWidth(480)

        self.setup_ui()

        if customer:
            self.load_customer()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 20)
        main_layout.setSpacing(15)

        # Cabeçalho
        title = QLabel(
            "Dados do cliente"
        )
        title.setStyleSheet(
            "font-size: 20px;"
            "font-weight: bold;"
            "color: #102B45;"
        )

        subtitle = QLabel(
            "Preencha as informações para registrar o cliente."
        )

        subtitle.setStyleSheet(
            "color: #718096;"
            "font-size: 12px;"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Formulário
        form = QFormLayout()
        form.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(
            "Nome completo"
        )

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText(
            "(61) 99999-9999"
        )
        self.phone_input.setMaxLength(20)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText(
            "cliente@email.com"
        )

        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText(
            "Endereço do cliente (opcional)"
        )

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText(
            "Observações sobre o cliente..."
        )
        self.notes_input.setMaximumHeight(90)

        form.addRow(
            "Nome completo *",
            self.name_input
        )

        form.addRow(
            "Telefone *",
            self.phone_input
        )

        form.addRow(
            "E-mail",
            self.email_input
        )

        form.addRow(
            "Endereço",
            self.address_input
        )

        form.addRow(
            "Observações",
            self.notes_input
        )

        main_layout.addLayout(form)

        cpf_notice = QLabel(
            "CPF: campo temporariamente indisponível. "
            "Será integrado após a implementação "
            "da criptografia dos dados pessoais."
        )

        cpf_notice.setWordWrap(True)
        cpf_notice.setStyleSheet(
            "color: #718096;"
            "font-size: 11px;"
            "background-color: #F1F5F9;"
            "padding: 9px;"
            "border-radius: 6px;"
        )

        main_layout.addWidget(cpf_notice)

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

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        main_layout.addWidget(buttons)

        self.name_input.setFocus()

    def load_customer(self):

        self.name_input.setText(
            self.customer["full_name"]
        )

        self.phone_input.setText(
            self.customer["phone"]
        )

        self.email_input.setText(
            self.customer["email"]
        )

        self.address_input.setText(
            self.customer["address"]
        )

        self.notes_input.setPlainText(
            self.customer["notes"]
        )

    def get_data(self):

        return {
            "full_name": self.name_input.text(),
            "phone": self.phone_input.text(),
            "email": self.email_input.text(),
            "address": self.address_input.text(),
            "notes": self.notes_input.toPlainText(),
        }
