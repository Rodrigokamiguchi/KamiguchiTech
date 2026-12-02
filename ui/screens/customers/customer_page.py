# -*- coding: utf-8 -*-
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QCheckBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QDialog,
)

from services.customer_service import (
    CustomerService,
    CustomerValidationError,
    CustomerNotFoundError,
)

from ui.screens.customers.customer_dialog import CustomerDialog


class CustomerPage(QWidget):

    def __init__(self):
        super().__init__()

        self.service = CustomerService()

        self.setup_ui()
        self.load_customers()

    # ======================================================
    # INTERFACE
    # ======================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(18)

        # Cabeçalho
        header = QVBoxLayout()

        title = QLabel("Clientes")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Cadastre e gerencie os clientes da assistência técnica."
        )
        subtitle.setObjectName("PageSubtitle")

        header.addWidget(title)
        header.addWidget(subtitle)

        main_layout.addLayout(header)

        # Barra de ferramentas
        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText(
            "Pesquisar por nome, telefone ou e-mail..."
        )

        self.search_input.textChanged.connect(
            lambda _: self.load_customers()
        )

        self.show_inactive = QCheckBox(
            "Mostrar inativos"
        )

        self.show_inactive.stateChanged.connect(
            lambda _: self.load_customers()
        )

        self.add_button = QPushButton(
            "+ Novo cliente"
        )
        self.add_button.setObjectName("PrimaryButton")
        self.add_button.clicked.connect(
            self.create_customer
        )

        toolbar.addWidget(self.search_input, stretch=1)
        toolbar.addWidget(self.show_inactive)
        toolbar.addWidget(self.add_button)

        main_layout.addLayout(toolbar)

        # Tabela
        self.table = QTableWidget()

        self.table.setObjectName("CustomerTable")
        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Nome",
            "Telefone",
            "E-mail",
            "Situação",
        ])

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.itemSelectionChanged.connect(
            self.update_action_buttons
        )

        self.table.itemDoubleClicked.connect(
            lambda _: self.edit_customer()
        )

        main_layout.addWidget(self.table, stretch=1)

        # Botões inferiores
        actions = QHBoxLayout()

        self.edit_button = QPushButton(
            "Editar cliente"
        )
        self.edit_button.setObjectName("SecondaryButton")
        self.edit_button.setEnabled(False)
        self.edit_button.clicked.connect(
            self.edit_customer
        )

        self.status_button = QPushButton(
            "Inativar cliente"
        )
        self.status_button.setObjectName("SecondaryButton")
        self.status_button.setEnabled(False)
        self.status_button.clicked.connect(
            self.toggle_customer_status
        )

        self.refresh_button = QPushButton(
            "Atualizar lista"
        )
        self.refresh_button.setObjectName("SecondaryButton")
        self.refresh_button.clicked.connect(
            self.load_customers
        )

        actions.addWidget(self.edit_button)
        actions.addWidget(self.status_button)
        actions.addStretch()
        actions.addWidget(self.refresh_button)

        main_layout.addLayout(actions)

        # Rodapé
        self.total_label = QLabel(
            "Clientes encontrados: 0"
        )
        self.total_label.setObjectName("PageSubtitle")

        main_layout.addWidget(self.total_label)

    # ======================================================
    # CARREGAMENTO DA LISTA
    # ======================================================

    def load_customers(self):

        try:

            customers = self.service.list_customers(
                search=self.search_input.text(),
                include_inactive=self.show_inactive.isChecked()
            )

            self.table.setSortingEnabled(False)
            self.table.setRowCount(0)

            for customer in customers:

                row = self.table.rowCount()
                self.table.insertRow(row)

                id_item = QTableWidgetItem(
                    str(customer["id"])
                )

                id_item.setData(
                    Qt.ItemDataRole.UserRole,
                    customer["id"]
                )

                name_item = QTableWidgetItem(
                    customer["full_name"]
                )

                phone_item = QTableWidgetItem(
                    customer["phone"]
                )

                email_item = QTableWidgetItem(
                    customer["email"]
                )

                status_item = QTableWidgetItem(
                    "Ativo" if customer["is_active"]
                    else "Inativo"
                )

                self.table.setItem(row, 0, id_item)
                self.table.setItem(row, 1, name_item)
                self.table.setItem(row, 2, phone_item)
                self.table.setItem(row, 3, email_item)
                self.table.setItem(row, 4, status_item)

            self.table.setSortingEnabled(True)

            self.total_label.setText(
                f"Clientes encontrados: {len(customers)}"
            )

            self.update_action_buttons()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao carregar clientes",
                str(error)
            )

    # ======================================================
    # CLIENTE SELECIONADO
    # ======================================================

    def get_selected_customer_id(self):

        row = self.table.currentRow()

        if row < 0:
            return None

        item = self.table.item(row, 0)

        if item is None:
            return None

        return item.data(
            Qt.ItemDataRole.UserRole
        )

    def update_action_buttons(self):

        customer_id = self.get_selected_customer_id()

        has_selection = customer_id is not None

        self.edit_button.setEnabled(has_selection)
        self.status_button.setEnabled(has_selection)

        if not has_selection:
            self.status_button.setText("Inativar cliente")
            return

        try:
            customer = self.service.get_by_id(customer_id)

            self.status_button.setText(
                "Inativar cliente"
                if customer["is_active"]
                else "Reativar cliente"
            )

        except CustomerNotFoundError:
            self.status_button.setEnabled(False)

    # ======================================================
    # CADASTRAR CLIENTE
    # ======================================================

    def create_customer(self):

        dialog = CustomerDialog(parent=self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:

            customer_id = self.service.save(**data)

            QMessageBox.information(
                self,
                "Cadastro concluído",
                f"Cliente cadastrado com sucesso!\n"
                f"Identificador: {customer_id}"
            )

            self.load_customers()

        except CustomerValidationError as error:

            QMessageBox.warning(
                self,
                "Dados inválidos",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao cadastrar",
                str(error)
            )

    # ======================================================
    # EDITAR CLIENTE
    # ======================================================

    def edit_customer(self):

        customer_id = self.get_selected_customer_id()

        if customer_id is None:
            return

        try:

            customer = self.service.get_by_id(customer_id)

            dialog = CustomerDialog(
                customer=customer,
                parent=self
            )

            if dialog.exec() != QDialog.DialogCode.Accepted:
                return

            data = dialog.get_data()

            self.service.save(
                **data,
                customer_id=customer_id
            )

            QMessageBox.information(
                self,
                "Cadastro atualizado",
                "Os dados do cliente foram atualizados."
            )

            self.load_customers()

        except CustomerValidationError as error:

            QMessageBox.warning(
                self,
                "Dados inválidos",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao editar",
                str(error)
            )

    # ======================================================
    # INATIVAR / REATIVAR CLIENTE
    # ======================================================

    def toggle_customer_status(self):

        customer_id = self.get_selected_customer_id()

        if customer_id is None:
            return

        try:

            customer = self.service.get_by_id(customer_id)

            new_status = not customer["is_active"]

            action = (
                "reativar" if new_status
                else "inativar"
            )

            response = QMessageBox.question(
                self,
                "Confirmar operação",
                f"Deseja realmente {action} "
                f"o cliente {customer['full_name']}?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            )

            if response != QMessageBox.StandardButton.Yes:
                return

            self.service.set_active(
                customer_id,
                new_status
            )

            status_message = (
                "reativado" if new_status
                else "inativado"
            )

            QMessageBox.information(
                self,
                "Operação concluída",
                f"Cliente {status_message} com sucesso."
            )

            self.load_customers()

        except CustomerNotFoundError as error:

            QMessageBox.warning(
                self,
                "Cliente não encontrado",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro na operação",
                str(error)
            )
