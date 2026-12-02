
# -*- coding: utf-8 -*-
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QCheckBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QDialog,
    QInputDialog,
)

from services.service_order_service import (
    ServiceOrderService,
    ServiceOrderValidationError,
    ServiceOrderNotFoundError,
    InvalidStatusTransitionError,
)

from models.service_order import OrderStatus

from ui.screens.service_orders.service_order_dialog import (
    ServiceOrderDialog,
)

from ui.screens.service_orders.service_order_details_dialog import (
    ServiceOrderDetailsDialog,
)

class ServiceOrderPage(QWidget):

    def __init__(self):
        super().__init__()

        self.service = ServiceOrderService()

        self.setup_ui()
        self.load_orders()

    # ======================================================
    # INTERFACE
    # ======================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(18)

        # Cabeçalho
        header = QVBoxLayout()

        title = QLabel("Ordens de Serviço")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Gerencie os atendimentos e acompanhe "
            "o andamento das manutenções."
        )
        subtitle.setObjectName("PageSubtitle")

        header.addWidget(title)
        header.addWidget(subtitle)

        main_layout.addLayout(header)

        # Barra de pesquisa e filtros
        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Pesquisar por código, protocolo, cliente ou equipamento..."
        )

        self.search_input.textChanged.connect(
            lambda _: self.load_orders()
        )

        self.status_filter = QComboBox()
        self.status_filter.setMinimumWidth(190)

        self.status_filter.addItem(
            "Todos os status",
            None
        )

        for status in OrderStatus.ALL:
            self.status_filter.addItem(
                OrderStatus.LABELS[status],
                status
            )

        self.status_filter.currentIndexChanged.connect(
            lambda _: self.load_orders()
        )

        self.show_closed = QCheckBox(
            "Incluir encerradas"
        )
        self.show_closed.setChecked(True)

        self.show_closed.stateChanged.connect(
            lambda _: self.load_orders()
        )

        self.new_button = QPushButton(
            "+ Nova Ordem de Serviço"
        )
        self.new_button.setObjectName("PrimaryButton")

        self.new_button.clicked.connect(
            self.create_order
        )

        toolbar.addWidget(self.search_input, stretch=1)
        toolbar.addWidget(self.status_filter)
        toolbar.addWidget(self.show_closed)
        toolbar.addWidget(self.new_button)

        main_layout.addLayout(toolbar)

        # Tabela de OS
        self.table = QTableWidget()

        self.table.setObjectName("CustomerTable")
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "Código",
            "Data de recebimento",
            "Cliente",
            "Equipamento",
            "Problema informado",
            "Status",
            "Protocolo",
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
            QHeaderView.ResizeMode.ResizeToContents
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

        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)

        self.table.itemSelectionChanged.connect(
            self.update_action_buttons
        )

        self.table.itemDoubleClicked.connect(
            lambda _: self.show_order_details()
        )

        main_layout.addWidget(self.table, stretch=1)

        # Ações inferiores
        actions = QHBoxLayout()

        self.details_button = QPushButton(
            "Visualizar detalhes"
        )
        self.details_button.setObjectName("SecondaryButton")
        self.details_button.setEnabled(False)

        self.details_button.clicked.connect(
            self.show_order_details
        )

        self.status_button = QPushButton(
            "Alterar status"
        )
        self.status_button.setObjectName("SecondaryButton")
        self.status_button.setEnabled(False)

        self.status_button.clicked.connect(
            self.change_status
        )

        self.refresh_button = QPushButton(
            "Atualizar lista"
        )
        self.refresh_button.setObjectName("SecondaryButton")

        self.refresh_button.clicked.connect(
            self.load_orders
        )

        actions.addWidget(self.details_button)
        actions.addWidget(self.status_button)
        actions.addStretch()
        actions.addWidget(self.refresh_button)

        main_layout.addLayout(actions)

        # Rodapé
        self.total_label = QLabel(
            "Ordens encontradas: 0"
        )

        self.total_label.setObjectName("PageSubtitle")

        main_layout.addWidget(self.total_label)

    # ======================================================
    # CARREGAR ORDENS DE SERVIÇO
    # ======================================================

    def load_orders(self):

        try:

            orders = self.service.list_orders(
                search=self.search_input.text(),
                status=self.status_filter.currentData(),
                include_closed=self.show_closed.isChecked()
            )

            self.table.setSortingEnabled(False)
            self.table.setRowCount(0)

            for order in orders:

                row = self.table.rowCount()
                self.table.insertRow(row)

                received_at = order["received_at"]

                received_text = (
                    received_at.strftime("%d/%m/%Y %H:%M")
                    if received_at
                    else ""
                )

                device_description = " ".join(
                    part for part in [
                        order["device_manufacturer"],
                        order["device_model"],
                        f"({order['device_category']})"
                    ]
                    if part
                )

                values = [
                    order["order_code"],
                    received_text,
                    order["customer_name"],
                    device_description,
                    order["reported_problem"],
                    order["status_label"],
                    order["protocol"],
                ]

                for column, value in enumerate(values):

                    item = QTableWidgetItem(
                        str(value or "")
                    )

                    if column == 0:
                        item.setData(
                            Qt.ItemDataRole.UserRole,
                            order["id"]
                        )

                    self.table.setItem(
                        row,
                        column,
                        item
                    )

            self.table.setSortingEnabled(True)

            self.total_label.setText(
                f"Ordens encontradas: {len(orders)}"
            )

            self.update_action_buttons()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao carregar ordens",
                str(error)
            )

    # ======================================================
    # IDENTIFICAR ORDEM SELECIONADA
    # ======================================================

    def get_selected_order_id(self):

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

        order_id = self.get_selected_order_id()

        has_selection = order_id is not None

        self.details_button.setEnabled(has_selection)
        self.status_button.setEnabled(has_selection)

        if not has_selection:
            return

        try:

            order = self.service.get_by_id(order_id)

            allowed = self.service.ALLOWED_TRANSITIONS.get(
                order["status"],
                set()
            )

            self.status_button.setEnabled(
                bool(allowed)
            )

        except ServiceOrderNotFoundError:
            self.status_button.setEnabled(False)

    # ======================================================
    # ABRIR NOVA ORDEM DE SERVIÇO
    # ======================================================

    def create_order(self):

        dialog = ServiceOrderDialog(parent=self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:

            result = self.service.create_order(
                **data
            )

            QMessageBox.information(
                self,
                "Ordem criada",
                (
                    "Ordem de Serviço criada com sucesso!\n\n"
                    f"Código: {result['order_code']}\n"
                    f"Protocolo: {result['protocol']}\n"
                    f"Status: {result['status_label']}"
                )
            )

            self.load_orders()

        except ServiceOrderValidationError as error:

            QMessageBox.warning(
                self,
                "Dados inválidos",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao criar ordem",
                str(error)
            )

   
    # ======================================================
    # VISUALIZAR DETALHES DA OS
    # ======================================================

    def show_order_details(self):

        order_id = self.get_selected_order_id()

        if order_id is None:
            return

        try:

            order = self.service.get_by_id(order_id)

            dialog = ServiceOrderDetailsDialog(
                order=order,
                parent=self
            )

            dialog.exec()

        except ServiceOrderNotFoundError as error:

            QMessageBox.warning(
                self,
                "Ordem não encontrada",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao abrir detalhes",
                str(error)
            )

    # ======================================================
    # ALTERAR STATUS DA ORDEM
    # ======================================================

    def change_status(self):

        order_id = self.get_selected_order_id()

        if order_id is None:
            return

        try:

            order = self.service.get_by_id(order_id)

            allowed = self.service.ALLOWED_TRANSITIONS.get(
                order["status"],
                set()
            )

            if not allowed:

                QMessageBox.information(
                    self,
                    "Sem alterações disponíveis",
                    "Esta ordem não possui outras transições de status."
                )

                return

            available_statuses = [
                status
                for status in OrderStatus.ALL
                if status in allowed
            ]

            labels = [
                OrderStatus.LABELS[status]
                for status in available_statuses
            ]

            selected_label, confirmed = QInputDialog.getItem(
                self,
                "Alterar status",
                f"Nova situação da OS {order['order_code']}:",
                labels,
                0,
                False
            )

            if not confirmed:
                return

            selected_status = available_statuses[
                labels.index(selected_label)
            ]

            reason, confirmed = QInputDialog.getText(
                self,
                "Motivo da alteração",
                ("Informe a justificativa obrigatória da reabertura:"
                 if order["status"] in OrderStatus.CLOSED
                 else "Informe o motivo da alteração (opcional):")
            )

            if not confirmed:
                return

            self.service.update_status(
                order_id=order_id,
                new_status=selected_status,
                reason=reason,
                changed_by="Administrador"
            )

            QMessageBox.information(
                self,
                "Status atualizado",
                (
                    f"A OS {order['order_code']} agora está "
                    f"como {selected_label}."
                )
            )

            self.load_orders()

        except InvalidStatusTransitionError as error:

            QMessageBox.warning(
                self,
                "Transição não permitida",
                str(error)
            )

        except ServiceOrderNotFoundError as error:

            QMessageBox.warning(
                self,
                "Ordem não encontrada",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao alterar status",
                str(error)
            )
