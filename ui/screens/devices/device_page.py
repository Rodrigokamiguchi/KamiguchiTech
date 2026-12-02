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

from services.device_service import (
    DeviceService,
    DeviceValidationError,
    DeviceNotFoundError,
)

from services.customer_service import CustomerService

from ui.screens.devices.device_dialog import DeviceDialog


class DevicePage(QWidget):

    def __init__(self):
        super().__init__()

        self.service = DeviceService()
        self.customer_service = CustomerService()

        self.setup_ui()
        self.load_devices()

    # ======================================================
    # INTERFACE
    # ======================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(18)

        # Cabeçalho
        header = QVBoxLayout()

        title = QLabel("Equipamentos")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Gerencie os equipamentos cadastrados na assistência."
        )

        subtitle.setObjectName("PageSubtitle")

        header.addWidget(title)
        header.addWidget(subtitle)

        main_layout.addLayout(header)

        # Barra de ferramentas
        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.search_input = QLineEdit()

        self.search_input.setPlaceholderText(
            "Pesquisar por cliente, modelo, fabricante ou série..."
        )

        self.search_input.textChanged.connect(
            lambda _: self.load_devices()
        )

        self.show_inactive = QCheckBox(
            "Mostrar inativos"
        )

        self.show_inactive.stateChanged.connect(
            lambda _: self.load_devices()
        )

        self.add_button = QPushButton(
            "+ Novo equipamento"
        )

        self.add_button.setObjectName("PrimaryButton")

        self.add_button.clicked.connect(
            self.create_device
        )

        toolbar.addWidget(self.search_input, stretch=1)
        toolbar.addWidget(self.show_inactive)
        toolbar.addWidget(self.add_button)

        main_layout.addLayout(toolbar)

        # Tabela
        self.table = QTableWidget()

        self.table.setObjectName("CustomerTable")
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Cliente",
            "Tipo",
            "Fabricante",
            "Modelo",
            "Nº de série",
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
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.Stretch
        )

        header.setSectionResizeMode(
            5,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            6,
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.itemSelectionChanged.connect(
            self.update_action_buttons
        )

        self.table.itemDoubleClicked.connect(
            lambda _: self.edit_device()
        )

        main_layout.addWidget(self.table, stretch=1)

        # Ações
        actions = QHBoxLayout()

        self.edit_button = QPushButton(
            "Editar equipamento"
        )

        self.edit_button.setObjectName("SecondaryButton")
        self.edit_button.setEnabled(False)

        self.edit_button.clicked.connect(
            self.edit_device
        )

        self.status_button = QPushButton(
            "Inativar equipamento"
        )

        self.status_button.setObjectName("SecondaryButton")
        self.status_button.setEnabled(False)

        self.status_button.clicked.connect(
            self.toggle_device_status
        )

        self.refresh_button = QPushButton(
            "Atualizar lista"
        )

        self.refresh_button.setObjectName("SecondaryButton")

        self.refresh_button.clicked.connect(
            self.load_devices
        )

        actions.addWidget(self.edit_button)
        actions.addWidget(self.status_button)
        actions.addStretch()
        actions.addWidget(self.refresh_button)

        main_layout.addLayout(actions)

        self.total_label = QLabel(
            "Equipamentos encontrados: 0"
        )

        self.total_label.setObjectName("PageSubtitle")

        main_layout.addWidget(self.total_label)

    # ======================================================
    # CARREGAR EQUIPAMENTOS
    # ======================================================

    def load_devices(self):

        try:

            devices = self.service.list_devices(
                search=self.search_input.text(),
                include_inactive=self.show_inactive.isChecked()
            )

            self.table.setSortingEnabled(False)
            self.table.setRowCount(0)

            for device in devices:

                row = self.table.rowCount()
                self.table.insertRow(row)

                id_item = QTableWidgetItem(
                    str(device["id"])
                )

                id_item.setData(
                    Qt.ItemDataRole.UserRole,
                    device["id"]
                )

                values = [
                    device["customer_name"],
                    device["category"],
                    device["manufacturer"],
                    device["model"],
                    device["serial_number"],
                    "Ativo" if device["is_active"] else "Inativo"
                ]

                self.table.setItem(row, 0, id_item)

                for column, value in enumerate(values, start=1):

                    self.table.setItem(
                        row,
                        column,
                        QTableWidgetItem(str(value or ""))
                    )

            self.table.setSortingEnabled(True)

            self.total_label.setText(
                f"Equipamentos encontrados: {len(devices)}"
            )

            self.update_action_buttons()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao carregar equipamentos",
                str(error)
            )

    # ======================================================
    # EQUIPAMENTO SELECIONADO
    # ======================================================

    def get_selected_device_id(self):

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

        device_id = self.get_selected_device_id()

        has_selection = device_id is not None

        self.edit_button.setEnabled(has_selection)
        self.status_button.setEnabled(has_selection)

        if not has_selection:
            self.status_button.setText("Inativar equipamento")
            return

        try:

            device = self.service.get_by_id(device_id)

            self.status_button.setText(
                "Inativar equipamento"
                if device["is_active"]
                else "Reativar equipamento"
            )

        except DeviceNotFoundError:
            self.status_button.setEnabled(False)

    # ======================================================
    # CADASTRAR EQUIPAMENTO
    # ======================================================

    def create_device(self):

        customers = self.customer_service.list_customers(
            include_inactive=False
        )

        if not customers:

            QMessageBox.information(
                self,
                "Nenhum cliente cadastrado",
                "Cadastre um cliente antes de registrar um equipamento."
            )

            return

        dialog = DeviceDialog(parent=self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:

            device_id = self.service.save(**data)

            QMessageBox.information(
                self,
                "Cadastro concluído",
                f"Equipamento cadastrado com sucesso!\n"
                f"Identificador: {device_id}"
            )

            self.load_devices()

        except DeviceValidationError as error:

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
    # EDITAR EQUIPAMENTO
    # ======================================================

    def edit_device(self):

        device_id = self.get_selected_device_id()

        if device_id is None:
            return

        try:

            device = self.service.get_by_id(
                device_id
            )

            dialog = DeviceDialog(
                device=device,
                parent=self
            )

            if dialog.exec() != QDialog.DialogCode.Accepted:
                return

            data = dialog.get_data()

            self.service.save(
                **data,
                device_id=device_id
            )

            QMessageBox.information(
                self,
                "Cadastro atualizado",
                "Os dados do equipamento foram atualizados."
            )

            self.load_devices()

        except DeviceValidationError as error:

            QMessageBox.warning(
                self,
                "Dados inválidos",
                str(error)
            )

        except DeviceNotFoundError as error:

            QMessageBox.warning(
                self,
                "Equipamento não encontrado",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao editar",
                str(error)
            )

    # ======================================================
    # INATIVAR / REATIVAR
    # ======================================================

    def toggle_device_status(self):

        device_id = self.get_selected_device_id()

        if device_id is None:
            return

        try:

            device = self.service.get_by_id(device_id)

            new_status = not device["is_active"]

            action = (
                "reativar" if new_status
                else "inativar"
            )

            response = QMessageBox.question(
                self,
                "Confirmar operação",
                f"Deseja realmente {action} "
                f"o equipamento {device['model'] or device['category']}?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            )

            if response != QMessageBox.StandardButton.Yes:
                return

            self.service.set_active(
                device_id,
                new_status
            )

            status_message = (
                "reativado" if new_status
                else "inativado"
            )

            QMessageBox.information(
                self,
                "Operação concluída",
                f"Equipamento {status_message} com sucesso."
            )

            self.load_devices()

        except DeviceNotFoundError as error:

            QMessageBox.warning(
                self,
                "Equipamento não encontrado",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro na operação",
                str(error)
            )
