# -*- coding: utf-8 -*-

from datetime import datetime, timezone
from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QWidget,
    QFormLayout,
    QTextEdit,
    QLineEdit,
    QMessageBox,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QSplitter,
    QScrollArea,
)

from models.service_order_details import TestStatus
from models.service_order import OrderStatus

from services.service_order_details_service import (
    ServiceOrderDetailsService,
    TechnicalRecordError,
)

class ServiceOrderDetailsDialog(QDialog):

    def __init__(self, order, parent=None):
        super().__init__(parent)

        self.order = order
        self.order_id = order["id"]
        self.read_only = order["status"] in OrderStatus.CLOSED

        self.technical_service = ServiceOrderDetailsService()
        
        self.editing_diagnosis_id = None
        self.diagnosis_records = {}

        self.editing_procedure_id = None
        self.procedure_records = {}
        self.editing_test_id = None
        self.test_records = {}

        self.setWindowTitle(
            f"Detalhes técnicos - {order['order_code']}"
        )

        self.setMinimumSize(850, 650)
        self.resize(1150, 780)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)

        self.setup_ui()
        self.load_diagnoses()
        self.load_procedures()
        self.load_tests()
        self.apply_read_only()

    # ==========================================
    # INTERFACE PRINCIPAL
    # ==========================================

    def apply_read_only(self):
        if not self.read_only:
            return
        for name, widget in vars(self).items():
            if name.endswith("_input") and isinstance(widget, QWidget):
                widget.setEnabled(False)
            if name.endswith(("_save_button", "_cancel_button", "_edit_button", "_delete_button")):
                widget.setEnabled(False)

    def setup_ui(self):

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        title = QLabel(
            f"Ordem de Serviço: {self.order['order_code']}"
        )
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            f"Cliente: {self.order['customer_name']} | "
            f"Status: {self.order['status_label']}"
        )
        subtitle.setObjectName("PageSubtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        if self.read_only:
            notice = QLabel("Ordem de Serviço encerrada — somente consulta. Reabra a OS para realizar alterações.")
            notice.setWordWrap(True)
            layout.addWidget(notice)

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_general_tab(),
            "Dados gerais"
        )

        self.tabs.addTab(
            self.create_diagnosis_tab(),
            "Diagnóstico"
        )

        self.tabs.addTab(
            self.create_procedures_tab(),
            "Procedimentos"
        )

        self.tabs.addTab(
            self.create_tests_tab(),
            "Testes"
        )

        layout.addWidget(self.tabs)

        close_button = QPushButton("Fechar")
        close_button.setObjectName("SecondaryButton")
        close_button.clicked.connect(self.accept)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

    # ==========================================
    # ABA DE DADOS GERAIS
    # ==========================================

    def create_general_tab(self):

        widget = QWidget()
        layout = QFormLayout(widget)

        layout.addRow(
            "Código:",
            QLabel(self.order["order_code"])
        )

        layout.addRow("Protocolo:", QLabel(self.order["protocol"]))

        layout.addRow(
            "Cliente:",
            QLabel(self.order["customer_name"])
        )

        layout.addRow(
            "Equipamento:",
            QLabel(
                f"{self.order['device_manufacturer']} "
                f"{self.order['device_model']}"
            )
        )

        layout.addRow(
            "Problema informado:",
            QLabel(self.order["reported_problem"])
        )

        physical_condition = QTextEdit()
        physical_condition.setReadOnly(True)
        physical_condition.setPlainText(
            self.order["physical_condition"] or ""
        )

        accessories = QTextEdit()
        accessories.setReadOnly(True)
        accessories.setPlainText(
            self.order["accessories_received"] or ""
        )

        notes = QTextEdit()
        notes.setReadOnly(True)
        notes.setPlainText(
            self.order["intake_notes"] or ""
        )

        layout.addRow("Estado físico:", physical_condition)
        layout.addRow("Acessórios:", accessories)
        layout.addRow("Observações:", notes)

        return widget

        # ==========================================
    # ABA DE DIAGNÓSTICO
    # ==========================================

    def create_diagnosis_tab(self):

        widget = QWidget()
        layout = QVBoxLayout(widget)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)

        form_panel = QWidget()
        form_layout = QVBoxLayout(form_panel)
        form_layout.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(form_panel)
        scroll.setMinimumHeight(100)
        splitter.addWidget(scroll)

        history_panel = QWidget()
        history_layout = QVBoxLayout(history_panel)
        history_layout.setContentsMargins(0, 0, 0, 0)
        splitter.addWidget(history_panel)

        form = QFormLayout()

        self.diagnosis_input = QTextEdit()
        self.diagnosis_input.setPlaceholderText(
            "Descreva o diagnóstico técnico..."
        )
        self.diagnosis_input.setFixedHeight(80)

        self.findings_input = QTextEdit()
        self.findings_input.setPlaceholderText(
            "Registre os problemas encontrados..."
        )
        self.findings_input.setFixedHeight(65)

        self.recommendation_input = QTextEdit()
        self.recommendation_input.setPlaceholderText(
            "Informe as recomendações técnicas..."
        )
        self.recommendation_input.setFixedHeight(65)

        self.technician_input = QLineEdit()
        self.technician_input.setText("Administrador")
        self.technician_input.setMaxLength(100)

        form.addRow(
            "Diagnóstico:",
            self.diagnosis_input
        )

        form.addRow(
            "Constatações:",
            self.findings_input
        )

        form.addRow(
            "Recomendações:",
            self.recommendation_input
        )

        form.addRow(
            "Responsável:",
            self.technician_input
        )

        form_layout.addLayout(form)

        # Botões do formulário

        form_buttons = QHBoxLayout()

        self.diagnosis_save_button = QPushButton(
            "Salvar diagnóstico"
        )

        self.diagnosis_save_button.setObjectName(
            "PrimaryButton"
        )

        self.diagnosis_save_button.clicked.connect(
            self.save_diagnosis
        )

        self.diagnosis_cancel_button = QPushButton(
            "Cancelar edição"
        )

        self.diagnosis_cancel_button.setObjectName(
            "SecondaryButton"
        )

        self.diagnosis_cancel_button.clicked.connect(
            self.clear_diagnosis_form
        )

        self.diagnosis_cancel_button.setEnabled(False)

        form_buttons.addWidget(
            self.diagnosis_save_button
        )

        form_buttons.addWidget(
            self.diagnosis_cancel_button
        )

        form_layout.addLayout(form_buttons)
        form_layout.addStretch()

        # Histórico

        history_layout.addWidget(
            QLabel("Histórico de diagnósticos:")
        )

        self.diagnosis_table = QTableWidget()

        self.diagnosis_table.setColumnCount(4)

        self.diagnosis_table.setHorizontalHeaderLabels([
            "ID",
            "Diagnóstico",
            "Responsável",
            "Data"
        ])

        self.diagnosis_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.diagnosis_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.diagnosis_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.diagnosis_table.verticalHeader().setVisible(
            False
        )

        header = self.diagnosis_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch
        )

        self.diagnosis_table.itemSelectionChanged.connect(
            self.update_diagnosis_buttons
        )

        self.diagnosis_table.cellDoubleClicked.connect(
            lambda row, column: self.edit_diagnosis()
        )

        self.diagnosis_table.setMinimumHeight(120)
        self.diagnosis_table.verticalHeader().setDefaultSectionSize(36)
        history_layout.addWidget(self.diagnosis_table, 1)

        # Botões de gerenciamento

        actions_layout = QHBoxLayout()

        self.diagnosis_edit_button = QPushButton(
            "Editar diagnóstico"
        )

        self.diagnosis_edit_button.setObjectName(
            "SecondaryButton"
        )

        self.diagnosis_edit_button.clicked.connect(
            self.edit_diagnosis
        )

        self.diagnosis_delete_button = QPushButton(
            "Excluir diagnóstico"
        )

        self.diagnosis_delete_button.setObjectName(
            "DangerButton"
        )

        self.diagnosis_delete_button.clicked.connect(
            self.delete_diagnosis
        )

        self.diagnosis_edit_button.setEnabled(False)
        self.diagnosis_delete_button.setEnabled(False)

        actions_layout.addWidget(
            self.diagnosis_edit_button
        )

        actions_layout.addWidget(
            self.diagnosis_delete_button
        )

        history_layout.addLayout(actions_layout)

        view_button = QPushButton("Visualizar detalhes")
        view_button.setObjectName("SecondaryButton")
        view_button.setEnabled(False)
        history_layout.addWidget(view_button)
        self.diagnosis_table.itemSelectionChanged.connect(
            lambda: view_button.setEnabled(self.get_selected_diagnosis_id() is not None)
        )
        view_button.clicked.connect(lambda: self.show_record_details(
            self.diagnosis_records.get(self.get_selected_diagnosis_id()),
            [('Diagnóstico', 'diagnosis'), ('Constatações', 'findings'), ('Recomendações', 'recommendation')]
        ))
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([260, 360])
        return widget
    
        # ==========================================
    # CARREGAR DIAGNÓSTICOS
    # ==========================================

    def load_diagnoses(self):

        try:

            records = self.technical_service.list_diagnoses(
                self.order_id
            )

            self.diagnosis_records = {
                record.id: record
                for record in records
            }

            self.diagnosis_table.clearSelection()

            self.diagnosis_table.setRowCount(
                len(records)
            )

            for row, record in enumerate(records):

                if record.diagnosed_at:

                    diagnosed_at = (
                        record.diagnosed_at
                        .replace(tzinfo=timezone.utc)
                        .astimezone()
                        .strftime("%d/%m/%Y %H:%M")
                    )

                else:

                    diagnosed_at = "Não informado"

                values = [
                    str(record.id),
                    record.diagnosis,
                    record.diagnosed_by or "Não informado",
                    diagnosed_at,
                ]

                for column, value in enumerate(values):

                    item = QTableWidgetItem(str(value))

                    item.setToolTip(str(value))

                    self.diagnosis_table.setItem(
                        row,
                        column,
                        item
                    )

            self.diagnosis_table.clearSelection()

            self.update_diagnosis_buttons()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao carregar diagnósticos",
                str(error)
            )

       # ==========================================
    # SALVAR OU ATUALIZAR DIAGNÓSTICO
    # ==========================================

    def save_diagnosis(self):
        if self.read_only:
            return

        diagnosis = (
            self.diagnosis_input.toPlainText().strip()
        )

        findings = (
            self.findings_input.toPlainText().strip()
        )

        recommendation = (
            self.recommendation_input.toPlainText().strip()
        )

        technician = (
            self.technician_input.text().strip()
        )

        if not diagnosis:

            QMessageBox.warning(
                self,
                "Diagnóstico obrigatório",
                "Informe o diagnóstico técnico."
            )

            return

        try:

            data = {
                "diagnosis": diagnosis,
                "findings": findings or None,
                "recommendation": recommendation or None,
                "diagnosed_by": technician or "Administrador",
            }

            if self.editing_diagnosis_id is None:

                self.technical_service.create_diagnosis(
                    service_order_id=self.order_id,
                    **data
                )

                message = (
                    "Diagnóstico registrado com sucesso."
                )

            else:

                self.technical_service.update_diagnosis(
                    diagnosis_id=self.editing_diagnosis_id,
                    **data
                )

                message = (
                    "Diagnóstico atualizado com sucesso."
                )

            self.clear_diagnosis_form()

            self.load_diagnoses()

            QMessageBox.information(
                self,
                "Sucesso",
                message
            )

        except TechnicalRecordError as error:

            QMessageBox.warning(
                self,
                "Não foi possível salvar",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao salvar diagnóstico",
                str(error)
            )

                # ==========================================
    # OBTER DIAGNÓSTICO SELECIONADO
    # ==========================================

    def get_selected_diagnosis_id(self):

        selected_rows = (
            self.diagnosis_table
            .selectionModel()
            .selectedRows()
        )

        if not selected_rows:

            return None

        row = selected_rows[0].row()

        item = self.diagnosis_table.item(row, 0)

        if item is None:

            return None

        return int(item.text())

    # ==========================================
    # ATUALIZAR BOTÕES
    # ==========================================

    def update_diagnosis_buttons(self):

        selected_id = self.get_selected_diagnosis_id()

        has_selection = selected_id is not None

        is_editing = (
            self.editing_diagnosis_id is not None
        )

        self.diagnosis_edit_button.setEnabled(
            has_selection and not is_editing and not self.read_only
        )

        self.diagnosis_delete_button.setEnabled(
            has_selection and not is_editing and not self.read_only
        )

    # ==========================================
    # EDITAR DIAGNÓSTICO
    # ==========================================

    def edit_diagnosis(self):
        if self.read_only:
            return

        if self.editing_diagnosis_id is not None:

            return

        diagnosis_id = (
            self.get_selected_diagnosis_id()
        )

        if diagnosis_id is None:

            return

        record = self.diagnosis_records.get(
            diagnosis_id
        )

        if record is None:

            QMessageBox.warning(
                self,
                "Diagnóstico não encontrado",
                "Não foi possível localizar o registro."
            )

            return

        self.editing_diagnosis_id = diagnosis_id

        self.diagnosis_input.setPlainText(
            record.diagnosis
        )

        self.findings_input.setPlainText(
            record.findings or ""
        )

        self.recommendation_input.setPlainText(
            record.recommendation or ""
        )

        self.technician_input.setText(
            record.diagnosed_by or "Administrador"
        )

        self.diagnosis_save_button.setText(
            "Salvar alterações"
        )

        self.diagnosis_cancel_button.setEnabled(True)

        self.diagnosis_table.setEnabled(False)

        self.update_diagnosis_buttons()

        self.diagnosis_input.setFocus()

    # ==========================================
    # LIMPAR FORMULÁRIO
    # ==========================================

    def clear_diagnosis_form(self):

        self.editing_diagnosis_id = None

        self.diagnosis_input.clear()

        self.findings_input.clear()

        self.recommendation_input.clear()

        self.technician_input.setText(
            "Administrador"
        )

        self.diagnosis_save_button.setText(
            "Salvar diagnóstico"
        )

        self.diagnosis_cancel_button.setEnabled(False)

        self.diagnosis_table.setEnabled(True)

        self.diagnosis_table.clearSelection()

        self.update_diagnosis_buttons()

    # ==========================================
    # EXCLUIR DIAGNÓSTICO
    # ==========================================

    def delete_diagnosis(self):
        if self.read_only:
            return

        if self.editing_diagnosis_id is not None:

            return

        diagnosis_id = (
            self.get_selected_diagnosis_id()
        )

        if diagnosis_id is None:

            return

        confirmation = QMessageBox.question(
            self,
            "Confirmar exclusão",
            (
                f"Deseja excluir o diagnóstico "
                f"#{diagnosis_id}?\n\n"
                "Esta ação não poderá ser desfeita."
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:

            return

        try:

            self.technical_service.delete_diagnosis(
                diagnosis_id
            )

            self.clear_diagnosis_form()

            self.load_diagnoses()

            QMessageBox.information(
                self,
                "Diagnóstico excluído",
                "O diagnóstico foi excluído com sucesso."
            )

        except TechnicalRecordError as error:

            QMessageBox.warning(
                self,
                "Não foi possível excluir",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Erro ao excluir diagnóstico",
                str(error)
            )

        # ==========================================
        # ABA DE PROCEDIMENTOS
        # ==========================================

    def create_procedures_tab(self):

        widget = QWidget()
        layout = QVBoxLayout(widget)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)

        form_panel = QWidget()
        form_layout = QVBoxLayout(form_panel)
        form_layout.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(form_panel)
        scroll.setMinimumHeight(100)
        splitter.addWidget(scroll)

        history_panel = QWidget()
        history_layout = QVBoxLayout(history_panel)
        history_layout.setContentsMargins(0, 0, 0, 0)
        splitter.addWidget(history_panel)

        form = QFormLayout()

        # Tipo de procedimento

        self.procedure_type_input = QComboBox()

        self.procedure_type_input.setEditable(True)

        self.procedure_type_input.addItems([
            "Selecione um procedimento",
            "Limpeza interna",
            "Limpeza externa",
            "Troca de pasta térmica",
            "Formatação",
            "Instalação de sistema operacional",
            "Instalação de drivers",
            "Instalação de software",
            "Remoção de malware",
            "Otimização do sistema",
            "Atualização de BIOS",
            "Substituição de SSD/HD",
            "Substituição de memória RAM",
            "Substituição de componentes",
            "Backup de arquivos",
            "Recuperação de arquivos",
            "Reparo de hardware",
            "Reparo de software",
            "Outros",
        ])

        self.procedure_type_input.lineEdit().setMaxLength(80)

        # Descrição

        self.procedure_description_input = QTextEdit()

        self.procedure_description_input.setPlaceholderText(
            "Descreva o procedimento realizado no equipamento..."
        )

        self.procedure_description_input.setFixedHeight(90)

        # Resultado

        self.procedure_result_input = QTextEdit()

        self.procedure_result_input.setPlaceholderText(
            "Informe o resultado obtido após o procedimento..."
        )

        self.procedure_result_input.setFixedHeight(70)

        # Observações

        self.procedure_notes_input = QTextEdit()

        self.procedure_notes_input.setPlaceholderText(
            "Registre observações adicionais, se necessário..."
        )

        self.procedure_notes_input.setFixedHeight(70)

        # Responsável técnico

        self.procedure_technician_input = QLineEdit()

        self.procedure_technician_input.setText(
            "Administrador"
        )

        self.procedure_technician_input.setMaxLength(100)

        # Adicionar campos ao formulário

        form.addRow(
            "Tipo de procedimento:",
            self.procedure_type_input
        )

        form.addRow(
            "Descrição:",
            self.procedure_description_input
        )

        form.addRow(
            "Resultado:",
            self.procedure_result_input
        )

        form.addRow(
            "Observações:",
            self.procedure_notes_input
        )

        form.addRow(
            "Responsável:",
            self.procedure_technician_input
        )

        form_layout.addLayout(form)

        form_buttons = QHBoxLayout()
        self.procedure_save_button = QPushButton("Registrar procedimento")
        self.procedure_save_button.setObjectName("PrimaryButton")
        self.procedure_save_button.clicked.connect(self.save_procedure)
        self.procedure_cancel_button = QPushButton("Cancelar edição")
        self.procedure_cancel_button.setObjectName("SecondaryButton")
        self.procedure_cancel_button.clicked.connect(self.clear_procedure_form)
        self.procedure_cancel_button.setEnabled(False)
        form_buttons.addWidget(self.procedure_save_button)
        form_buttons.addWidget(self.procedure_cancel_button)
        form_layout.addLayout(form_buttons)
        form_layout.addStretch()

        history_layout.addWidget(QLabel("Histórico de procedimentos:"))
        self.procedure_table = QTableWidget(0, 5)
        self.procedure_table.setHorizontalHeaderLabels([
            "ID", "Procedimento", "Descrição", "Responsável", "Data"
        ])
        self.procedure_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.procedure_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.procedure_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.procedure_table.verticalHeader().setVisible(False)
        header = self.procedure_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.procedure_table.setMinimumHeight(120)
        self.procedure_table.verticalHeader().setDefaultSectionSize(36)
        history_layout.addWidget(self.procedure_table, 1)

        actions = QHBoxLayout()
        self.procedure_edit_button = QPushButton("Editar procedimento")
        self.procedure_edit_button.setObjectName("SecondaryButton")
        self.procedure_edit_button.clicked.connect(self.edit_procedure)
        self.procedure_delete_button = QPushButton("Excluir procedimento")
        self.procedure_delete_button.setObjectName("DangerButton")
        self.procedure_delete_button.clicked.connect(self.delete_procedure)
        self.procedure_edit_button.setEnabled(False)
        self.procedure_delete_button.setEnabled(False)
        actions.addWidget(self.procedure_edit_button)
        actions.addWidget(self.procedure_delete_button)
        history_layout.addLayout(actions)
        self.procedure_table.itemSelectionChanged.connect(self.update_procedure_buttons)
        self.procedure_table.cellDoubleClicked.connect(lambda row, column: self.edit_procedure())
        view_button = QPushButton("Visualizar detalhes")
        view_button.setObjectName("SecondaryButton")
        view_button.setEnabled(False)
        history_layout.addWidget(view_button)
        self.procedure_table.itemSelectionChanged.connect(
            lambda: view_button.setEnabled(self.get_selected_procedure_id() is not None)
        )
        view_button.clicked.connect(lambda: self.show_record_details(
            self.procedure_records.get(self.get_selected_procedure_id()),
            [('Procedimento', 'procedure_type'), ('Descrição', 'description'), ('Resultado', 'result'), ('Observações', 'notes')]
        ))
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([260, 360])
        return widget

    def save_procedure(self):
        if self.read_only:
            return
        procedure_type = self.procedure_type_input.currentText().strip()
        description = self.procedure_description_input.toPlainText().strip()
        if not procedure_type or procedure_type == "Selecione um procedimento":
            QMessageBox.warning(self, "Procedimento obrigatório", "Informe o tipo de procedimento realizado.")
            return
        if not description:
            QMessageBox.warning(self, "Descrição obrigatória", "Descreva o procedimento realizado.")
            return
        data = {
            "procedure_type": procedure_type,
            "description": description,
            "result": self.procedure_result_input.toPlainText().strip() or None,
            "notes": self.procedure_notes_input.toPlainText().strip() or None,
            "performed_by": self.procedure_technician_input.text().strip() or "Administrador",
        }
        try:
            if self.editing_procedure_id is None:
                self.technical_service.create_procedure(
                    service_order_id=self.order_id,
                    performed_at=datetime.now(timezone.utc).replace(tzinfo=None),
                    **data,
                )
                message = "Procedimento registrado com sucesso."
            else:
                self.technical_service.update_procedure(procedure_id=self.editing_procedure_id, **data)
                message = "Procedimento atualizado com sucesso."
            self.clear_procedure_form()
            self.load_procedures()
            QMessageBox.information(self, "Sucesso", message)
        except TechnicalRecordError as error:
            QMessageBox.warning(self, "Não foi possível salvar", str(error))
        except Exception as error:
            QMessageBox.critical(self, "Erro ao salvar procedimento", str(error))

    def load_procedures(self):
        try:
            records = self.technical_service.list_procedures(self.order_id)
            self.procedure_records = {record.id: record for record in records}
            self.procedure_table.clearSelection()
            self.procedure_table.setRowCount(len(records))
            for row, record in enumerate(records):
                date = record.performed_at
                if date is not None:
                    if date.tzinfo is None:
                        date = date.replace(tzinfo=timezone.utc)
                    date = date.astimezone().strftime("%d/%m/%Y %H:%M")
                else:
                    date = "Não informado"
                values = [record.id, record.procedure_type, record.description,
                          record.performed_by or "Não informado", date]
                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value))
                    item.setToolTip(str(value))
                    self.procedure_table.setItem(row, column, item)
            self.procedure_table.clearSelection()
            self.update_procedure_buttons()
        except Exception as error:
            QMessageBox.critical(self, "Erro ao carregar procedimentos", str(error))

    def get_selected_procedure_id(self):
        rows = self.procedure_table.selectionModel().selectedRows()
        if not rows:
            return None
        item = self.procedure_table.item(rows[0].row(), 0)
        return int(item.text()) if item is not None else None

    def update_procedure_buttons(self):
        enabled = not self.read_only and self.get_selected_procedure_id() is not None and self.editing_procedure_id is None
        self.procedure_edit_button.setEnabled(enabled)
        self.procedure_delete_button.setEnabled(enabled)

    def edit_procedure(self):
        if self.read_only:
            return
        if self.editing_procedure_id is not None:
            return
        procedure_id = self.get_selected_procedure_id()
        if procedure_id is None:
            return
        record = self.procedure_records.get(procedure_id)
        if record is None:
            QMessageBox.warning(self, "Procedimento não encontrado", "Não foi possível localizar o registro.")
            return
        self.editing_procedure_id = procedure_id
        self.procedure_type_input.setCurrentText(record.procedure_type)
        self.procedure_description_input.setPlainText(record.description)
        self.procedure_result_input.setPlainText(record.result or "")
        self.procedure_notes_input.setPlainText(record.notes or "")
        self.procedure_technician_input.setText(record.performed_by or "Administrador")
        self.procedure_save_button.setText("Salvar alterações")
        self.procedure_cancel_button.setEnabled(True)
        self.procedure_table.setEnabled(False)
        self.update_procedure_buttons()
        self.procedure_description_input.setFocus()

    def clear_procedure_form(self):
        self.editing_procedure_id = None
        self.procedure_type_input.setCurrentIndex(0)
        self.procedure_description_input.clear()
        self.procedure_result_input.clear()
        self.procedure_notes_input.clear()
        self.procedure_technician_input.setText("Administrador")
        self.procedure_save_button.setText("Registrar procedimento")
        self.procedure_cancel_button.setEnabled(False)
        self.procedure_table.setEnabled(True)
        self.procedure_table.clearSelection()
        self.update_procedure_buttons()

    def delete_procedure(self):
        if self.read_only:
            return
        if self.editing_procedure_id is not None:
            return
        procedure_id = self.get_selected_procedure_id()
        if procedure_id is None or procedure_id not in self.procedure_records:
            return
        confirmation = QMessageBox.question(
            self, "Confirmar exclusão",
            f"Deseja excluir o procedimento #{procedure_id}?\n\nEsta ação não poderá ser desfeita.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirmation != QMessageBox.StandardButton.Yes:
            return
        try:
            self.technical_service.delete_procedure(procedure_id)
            self.clear_procedure_form()
            self.load_procedures()
            QMessageBox.information(self, "Procedimento excluído", "O procedimento foi excluído com sucesso.")
        except TechnicalRecordError as error:
            QMessageBox.warning(self, "Não foi possível excluir", str(error))
        except Exception as error:
            QMessageBox.critical(self, "Erro ao excluir procedimento", str(error))

    # ==========================================
    # ABA DE TESTES
    # ==========================================

    def create_tests_tab(self):

        widget = QWidget()
        layout = QVBoxLayout(widget)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)

        form_panel = QWidget()
        form_layout = QVBoxLayout(form_panel)
        form_layout.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(form_panel)
        scroll.setMinimumHeight(100)
        splitter.addWidget(scroll)

        history_panel = QWidget()
        history_layout = QVBoxLayout(history_panel)
        history_layout.setContentsMargins(0, 0, 0, 0)
        splitter.addWidget(history_panel)

        form = QFormLayout()

        # Nome do teste

        self.test_name_input = QComboBox()
        self.test_name_input.setEditable(True)

        self.test_name_input.addItems([
            "Selecione um teste",
            "Inicialização do sistema",
            "Desempenho do sistema",
            "Temperatura do processador",
            "Temperatura da placa de vídeo",
            "Memória RAM",
            "Integridade do SSD/HD",
            "Processador",
            "Placa de vídeo",
            "Conexão Wi-Fi",
            "Conexão Ethernet",
            "Bluetooth",
            "Portas USB",
            "Porta HDMI",
            "Teclado",
            "Touchpad",
            "Tela",
            "Áudio",
            "Microfone",
            "Webcam",
            "Bateria",
            "Carregador",
            "Sistema de refrigeração",
            "Estabilidade do sistema",
            "Outros",
        ])

        self.test_name_input.lineEdit().setMaxLength(150)

        # Resultado esperado

        self.test_expected_input = QTextEdit()

        self.test_expected_input.setPlaceholderText(
            "Informe o comportamento esperado..."
        )

        self.test_expected_input.setFixedHeight(65)

        # Resultado obtido

        self.test_actual_input = QTextEdit()

        self.test_actual_input.setPlaceholderText(
            "Informe o resultado obtido durante o teste..."
        )

        self.test_actual_input.setFixedHeight(65)

        # Status do teste

        self.test_status_input = QComboBox()

        self.test_status_input.addItem(
            "Selecione o resultado", None
        )

        self.test_status_input.addItem(
            "Aprovado", TestStatus.PASSED
        )

        self.test_status_input.addItem(
            "Reprovado", TestStatus.FAILED
        )

        self.test_status_input.addItem(
            "Não aplicável", TestStatus.NOT_APPLICABLE
        )

        # Observações

        self.test_notes_input = QTextEdit()

        self.test_notes_input.setPlaceholderText(
            "Registre observações adicionais..."
        )

        self.test_notes_input.setFixedHeight(65)

        # Responsável técnico

        self.test_technician_input = QLineEdit()

        self.test_technician_input.setText(
            "Administrador"
        )

        self.test_technician_input.setMaxLength(100)

        # Formulário

        form.addRow(
            "Nome do teste:",
            self.test_name_input
        )

        form.addRow(
            "Resultado esperado:",
            self.test_expected_input
        )

        form.addRow(
            "Resultado obtido:",
            self.test_actual_input
        )

        form.addRow(
            "Situação:",
            self.test_status_input
        )

        form.addRow(
            "Observações:",
            self.test_notes_input
        )

        form.addRow(
            "Responsável:",
            self.test_technician_input
        )

        form_layout.addLayout(form)

        form_buttons = QHBoxLayout()
        self.test_save_button = QPushButton("Registrar teste")
        self.test_save_button.setObjectName("PrimaryButton")
        self.test_save_button.clicked.connect(self.save_test)
        self.test_cancel_button = QPushButton("Cancelar edição")
        self.test_cancel_button.setObjectName("SecondaryButton")
        self.test_cancel_button.clicked.connect(self.clear_test_form)
        self.test_cancel_button.setEnabled(False)
        form_buttons.addWidget(self.test_save_button)
        form_buttons.addWidget(self.test_cancel_button)
        form_layout.addLayout(form_buttons)
        form_layout.addStretch()

        history_layout.addWidget(QLabel("Histórico de testes técnicos:"))
        self.test_table = QTableWidget(0, 6)
        self.test_table.setHorizontalHeaderLabels([
            "ID", "Teste", "Situação", "Resultado obtido", "Responsável", "Data"
        ])
        self.test_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.test_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.test_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.test_table.verticalHeader().setVisible(False)
        header = self.test_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.test_table.setMinimumHeight(120)
        self.test_table.verticalHeader().setDefaultSectionSize(36)
        history_layout.addWidget(self.test_table, 1)

        actions = QHBoxLayout()
        self.test_edit_button = QPushButton("Editar teste")
        self.test_edit_button.setObjectName("SecondaryButton")
        self.test_edit_button.clicked.connect(self.edit_test)
        self.test_delete_button = QPushButton("Excluir teste")
        self.test_delete_button.setObjectName("DangerButton")
        self.test_delete_button.clicked.connect(self.delete_test)
        self.test_edit_button.setEnabled(False)
        self.test_delete_button.setEnabled(False)
        actions.addWidget(self.test_edit_button)
        actions.addWidget(self.test_delete_button)
        history_layout.addLayout(actions)
        self.test_table.itemSelectionChanged.connect(self.update_test_buttons)
        self.test_table.cellDoubleClicked.connect(lambda row, column: self.edit_test())
        view_button = QPushButton("Visualizar detalhes")
        view_button.setObjectName("SecondaryButton")
        view_button.setEnabled(False)
        history_layout.addWidget(view_button)
        self.test_table.itemSelectionChanged.connect(
            lambda: view_button.setEnabled(self.get_selected_test_id() is not None)
        )
        view_button.clicked.connect(lambda: self.show_record_details(
            self.test_records.get(self.get_selected_test_id()),
            [('Teste', 'test_name'), ('Resultado esperado', 'expected_result'), ('Resultado obtido', 'actual_result'), ('Observações', 'notes')]
        ))
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setSizes([260, 360])
        return widget

    def save_test(self):
        if self.read_only:
            return
        name = self.test_name_input.currentText().strip()
        status = self.test_status_input.currentData()
        actual = self.test_actual_input.toPlainText().strip()
        if not name or name == "Selecione um teste":
            QMessageBox.warning(self, "Teste obrigatório", "Informe o nome do teste realizado.")
            return
        if status is None:
            QMessageBox.warning(self, "Situação obrigatória", "Selecione o resultado do teste.")
            return
        if status != TestStatus.NOT_APPLICABLE and not actual:
            QMessageBox.warning(self, "Resultado obrigatório", "Informe o resultado obtido.")
            return
        data = {
            "test_name": name,
            "expected_result": self.test_expected_input.toPlainText().strip() or None,
            "actual_result": actual or None,
            "status": status,
            "notes": self.test_notes_input.toPlainText().strip() or None,
            "tested_by": self.test_technician_input.text().strip() or "Administrador",
        }
        try:
            if self.editing_test_id is None:
                self.technical_service.create_test(service_order_id=self.order_id, **data)
                message = "Teste registrado com sucesso."
            else:
                self.technical_service.update_test(test_id=self.editing_test_id, **data)
                message = "Teste atualizado com sucesso."
            self.clear_test_form()
            self.load_tests()
            QMessageBox.information(self, "Sucesso", message)
        except TechnicalRecordError as error:
            QMessageBox.warning(self, "Não foi possível salvar", str(error))
        except Exception as error:
            QMessageBox.critical(self, "Erro ao salvar teste", str(error))

    def load_tests(self):
        try:
            records = self.technical_service.list_tests(self.order_id)
            self.test_records = {record.id: record for record in records}
            labels = {
                TestStatus.PASSED: "Aprovado",
                TestStatus.FAILED: "Reprovado",
                TestStatus.NOT_APPLICABLE: "Não aplicável",
            }
            self.test_table.clearSelection()
            self.test_table.setRowCount(len(records))
            for row, record in enumerate(records):
                date = record.tested_at
                if date is not None:
                    if date.tzinfo is None:
                        date = date.replace(tzinfo=timezone.utc)
                    date = date.astimezone().strftime("%d/%m/%Y %H:%M")
                else:
                    date = "Não informado"
                values = [record.id, record.test_name, labels.get(record.status, record.status),
                          record.actual_result or "Não informado", record.tested_by or "Não informado", date]
                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value))
                    item.setToolTip(str(value))
                    self.test_table.setItem(row, column, item)
            self.test_table.clearSelection()
            self.update_test_buttons()
        except Exception as error:
            QMessageBox.critical(self, "Erro ao carregar testes", str(error))

    def get_selected_test_id(self):
        rows = self.test_table.selectionModel().selectedRows()
        if not rows:
            return None
        item = self.test_table.item(rows[0].row(), 0)
        return int(item.text()) if item is not None else None

    def update_test_buttons(self):
        enabled = not self.read_only and self.get_selected_test_id() in self.test_records and self.editing_test_id is None
        self.test_edit_button.setEnabled(enabled)
        self.test_delete_button.setEnabled(enabled)

    def edit_test(self):
        if self.read_only:
            return
        if self.editing_test_id is not None:
            return
        test_id = self.get_selected_test_id()
        record = self.test_records.get(test_id)
        if record is None:
            return
        self.editing_test_id = test_id
        self.test_name_input.setCurrentText(record.test_name)
        self.test_expected_input.setPlainText(record.expected_result or "")
        self.test_actual_input.setPlainText(record.actual_result or "")
        index = self.test_status_input.findData(record.status)
        self.test_status_input.setCurrentIndex(max(0, index))
        self.test_notes_input.setPlainText(record.notes or "")
        self.test_technician_input.setText(record.tested_by or "Administrador")
        self.test_save_button.setText("Salvar alterações")
        self.test_cancel_button.setEnabled(True)
        self.test_table.setEnabled(False)
        self.update_test_buttons()
        self.test_name_input.setFocus()

    def clear_test_form(self):
        self.editing_test_id = None
        self.test_name_input.setCurrentIndex(0)
        self.test_name_input.setEditText("Selecione um teste")
        self.test_expected_input.clear()
        self.test_actual_input.clear()
        self.test_status_input.setCurrentIndex(0)
        self.test_notes_input.clear()
        self.test_technician_input.setText("Administrador")
        self.test_save_button.setText("Registrar teste")
        self.test_cancel_button.setEnabled(False)
        self.test_table.setEnabled(True)
        self.test_table.clearSelection()
        self.update_test_buttons()

    def delete_test(self):
        if self.read_only:
            return
        if self.editing_test_id is not None:
            return
        test_id = self.get_selected_test_id()
        if test_id not in self.test_records:
            return
        confirmation = QMessageBox.question(
            self, "Confirmar exclusão",
            f"Deseja excluir o teste #{test_id}?\n\nEsta ação não poderá ser desfeita.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if confirmation != QMessageBox.StandardButton.Yes:
            return
        try:
            self.technical_service.delete_test(test_id)
            self.clear_test_form()
            self.load_tests()
            QMessageBox.information(self, "Teste excluído", "O teste foi excluído com sucesso.")
        except TechnicalRecordError as error:
            QMessageBox.warning(self, "Não foi possível excluir", str(error))
        except Exception as error:
            QMessageBox.critical(self, "Erro ao excluir teste", str(error))

    def show_record_details(self, record, fields):
        if record is None:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Detalhes do registro #{record.id}")
        dialog.resize(680, 480)
        layout = QVBoxLayout(dialog)
        details = QTextEdit()
        details.setReadOnly(True)
        details.setPlainText("\n\n".join(
            f"{label}:\n{getattr(record, field, None) or 'Não informado'}"
            for label, field in fields
        ))
        layout.addWidget(details)
        close = QPushButton("Fechar")
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec()
