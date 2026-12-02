# -*- coding: utf-8 -*-
import sys
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon, QPixmap
from core.brand import asset_path
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QGridLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
)
from core.database import engine, SessionLocal
from sqlalchemy import select, func
from models.finance import Ledger
from services.finance import money, totals
from models import finance
from ui.screens.business import FinancePage, DocumentsPage, BackupPage, SettingsPage, CatalogPage
from models.base import Base
from models.customer import Customer
from models.device import Device


from ui.screens.customers.customer_page import CustomerPage
from ui.screens.devices.device_page import DevicePage

from models.service_order import (
    ServiceOrder, OrderStatus,
    ServiceOrderStatusHistory,
)

from ui.screens.service_orders.service_order_page import ServiceOrderPage


# ==========================================================
# IDENTIDADE VISUAL
# ==========================================================

APP_STYLE = """
QMainWindow {
    background-color: #F3F6FA;
}

QWidget {
    font-family: Segoe UI;
    color: #172B3D;
}

QFrame#Sidebar {
    background-color: #081B2D;
    border: none;
}

QLabel#BrandName {
    color: #FFFFFF;
    font-size: 18px;
    font-weight: bold;
}

QLabel#BrandSubtitle {
    color: #00C8F0;
    font-size: 10px;
    font-weight: bold;
}

QFrame#LogoIcon {
    background-color: #00C8F0;
    border-radius: 10px;
}

QLabel#LogoLetter {
    color: #081B2D;
    font-size: 25px;
    font-weight: bold;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #B9C9D8;
    border: none;
    border-radius: 8px;
    padding: 12px;
    text-align: left;
    font-size: 13px;
}

QPushButton#NavButton:hover {
    background-color: #12334C;
    color: #FFFFFF;
}

QPushButton#NavButton[active="true"] {
    background-color: #123A56;
    color: #00D9F5;
    font-weight: bold;
}

QLabel#PageTitle {
    color: #102B45;
    font-size: 25px;
    font-weight: bold;
}

QLabel#PageSubtitle {
    color: #718096;
    font-size: 12px;
}

QFrame#MetricCard {
    background-color: #FFFFFF;
    border: 1px solid #E5EAF0;
    border-radius: 12px;
}

QLabel#MetricTitle {
    color: #718096;
    font-size: 12px;
}

QLabel#MetricValue {
    color: #102B45;
    font-size: 27px;
    font-weight: bold;
}

QFrame#ContentCard {
    background-color: #FFFFFF;
    border: 1px solid #E5EAF0;
    border-radius: 12px;
}

QLabel#SectionTitle {
    color: #102B45;
    font-size: 16px;
    font-weight: bold;
}

QLabel#PlaceholderText {
    color: #718096;
    font-size: 14px;
}

QLabel#Footer {
    color: #8B9BAA;
    font-size: 10px;
}


QLineEdit,
QTextEdit {
    background-color: #FFFFFF;
    border: 1px solid #DCE4EC;
    border-radius: 7px;
    padding: 9px;
    font-size: 12px;
    selection-background-color: #00A9D5;
}

QLineEdit:focus,
QTextEdit:focus {
    border: 1px solid #00A9D5;
}

QPushButton#PrimaryButton {
    background-color: #008FB8;
    color: #FFFFFF;
    border: none;
    border-radius: 7px;
    padding: 10px 16px;
    font-weight: bold;
}

QPushButton#PrimaryButton:hover {
    background-color: #00799D;
}

QPushButton#SecondaryButton {
    background-color: #FFFFFF;
    color: #102B45;
    border: 1px solid #DCE4EC;
    border-radius: 7px;
    padding: 9px 14px;
}

QPushButton#SecondaryButton:hover {
    background-color: #EAF3F8;
}

QTableWidget#CustomerTable {
    background-color: #FFFFFF;
    alternate-background-color: #F6F9FC;
    border: 1px solid #E5EAF0;
    border-radius: 8px;
    gridline-color: #EAF0F5;
    selection-background-color: #DDF4FA;
    selection-color: #102B45;
    font-size: 12px;
}

QHeaderView::section {
    background-color: #EDF2F7;
    color: #34495E;
    padding: 10px;
    border: none;
    border-bottom: 1px solid #DCE4EC;
    font-weight: bold;
}

QCheckBox {
    spacing: 7px;
    color: #526579;
    font-size: 12px;
}


QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #DCE4EC;
    border-radius: 7px;
    padding: 8px;
    font-size: 12px;
}

QComboBox:focus {
    border: 1px solid #00A9D5;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    selection-background-color: #DDF4FA;
    selection-color: #102B45;
    padding: 5px;
}

"""


# ==========================================================
# COMPONENTE: CARD DE INDICADORES
# ==========================================================

class MetricCard(QFrame):

    def __init__(self, title, value, description):
        super().__init__()

        self.setObjectName("MetricCard")
        self.setMinimumHeight(125)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setObjectName("MetricTitle")

        value_label = self.value_label = QLabel(value)
        value_label.setObjectName("MetricValue")

        description_label = QLabel(description)
        description_label.setObjectName("PageSubtitle")

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(description_label)
        layout.addStretch()


# ==========================================================
# TELA: DASHBOARD
# ==========================================================

class DashboardPage(QWidget):

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(22)

        # Cabeçalho
        header = QHBoxLayout()

        title_area = QVBoxLayout()

        title = QLabel("Visão geral")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Bem-vindo ao painel da Kamiguchi Tech."
        )
        subtitle.setObjectName("PageSubtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        current_date = self.current_date = QLabel(
            date.today().strftime("%d/%m/%Y")
        )
        current_date.setObjectName("PageSubtitle")

        current_date.setAlignment(
            Qt.AlignmentFlag.AlignRight |
            Qt.AlignmentFlag.AlignVCenter
        )

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(current_date)

        main_layout.addLayout(header)

        # Indicadores
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(15)

        cards = self.cards = [
            MetricCard(
                "CLIENTES CADASTRADOS",
                "0",
                "Clientes registrados"
            ),
            MetricCard(
                "ORDENS DE SERVIÇO",
                "0",
                "Total de atendimentos"
            ),
            MetricCard(
                "EM ANDAMENTO",
                "0",
                "Atendimentos não encerrados"
            ),
            MetricCard(
                "RECEITA DO MÊS",
                "R$ 0,00",
                "Recebimentos líquidos do mês"
            )
        ]

        for index, card in enumerate(cards):
            row = index // 2
            column = index % 2

            metrics_layout.addWidget(
                card,
                row,
                column
            )

        main_layout.addLayout(metrics_layout)

        # Atividades recentes
        activity_card = QFrame()
        activity_card.setObjectName("ContentCard")

        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setContentsMargins(20, 20, 20, 20)
        activity_layout.setSpacing(15)

        activity_title = QLabel(
            "Ordens de serviço recentes"
        )
        activity_title.setObjectName("SectionTitle")

        activity_description = self.activity_description = QLabel(
            "Nenhuma ordem de serviço cadastrada.\n\n"
            "As últimas ordens aparecerão aqui após o cadastro."
        )

        activity_description.setObjectName(
            "PlaceholderText"
        )

        activity_description.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        activity_description.setMinimumHeight(160)

        activity_layout.addWidget(activity_title)
        activity_layout.addWidget(activity_description)

        self.recent = QTableWidget(0, 4)
        self.recent.setHorizontalHeaderLabels(["OS", "Protocolo", "Cliente", "Status"])
        self.recent.verticalHeader().hide()
        self.recent.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.recent.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.recent.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.recent.setMinimumHeight(210)
        activity_layout.addWidget(self.recent)
        main_layout.addWidget(activity_card)
        main_layout.addStretch()
        self.refresh()

    def refresh(self):
        today = date.today()
        self.current_date.setText(today.strftime("%d/%m/%Y"))
        with SessionLocal() as session:
            clients = session.scalar(select(func.count(Customer.id)))
            orders = session.scalar(select(func.count(ServiceOrder.id)))
            active = session.scalar(select(func.count(ServiceOrder.id)).where(ServiceOrder.status.not_in(OrderStatus.CLOSED)))
            ledger = list(session.scalars(select(Ledger).where(Ledger.date.startswith(today.strftime("%Y-%m-")))))
            paid, _, _ = totals(ledger)
            recent = [(o.order_code, o.protocol, name, OrderStatus.LABELS.get(o.status, o.status))
                      for o, name in session.execute(select(ServiceOrder, Customer.full_name).join(Customer, Customer.id == ServiceOrder.customer_id).order_by(ServiceOrder.created_at.desc(), ServiceOrder.id.desc()).limit(5))]
        for card, value in zip(self.cards, (clients, orders, active, money(paid))):
            card.value_label.setText(str(value))
        self.recent.setRowCount(len(recent))
        for i, row in enumerate(recent):
            for j, value in enumerate(row):
                self.recent.setItem(i, j, QTableWidgetItem(str(value)))
        self.recent.setVisible(bool(recent))
        self.activity_description.setVisible(not recent)

    def run(self, fn):
        from PySide6.QtWidgets import QMessageBox
        try:
            fn()
        except Exception as exc:
            QMessageBox.warning(self, "Atenção", str(exc))


# ==========================================================
# TELA: MÓDULOS A IMPLEMENTAR
# ==========================================================

class PlaceholderPage(QWidget):

    def __init__(self, title, description):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        page_title = QLabel(title)
        page_title.setObjectName("PageTitle")

        page_description = QLabel(description)
        page_description.setObjectName("PageSubtitle")

        content = QFrame()
        content.setObjectName("ContentCard")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(25, 25, 25, 25)

        message = QLabel(
            "Módulo preparado para desenvolvimento.\n\n"
            "Esta funcionalidade será implementada "
            "nas próximas etapas do projeto."
        )

        message.setObjectName("PlaceholderText")
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)

        content_layout.addWidget(message)

        layout.addWidget(page_title)
        layout.addWidget(page_description)
        layout.addWidget(content, stretch=1)


# ==========================================================
# JANELA PRINCIPAL
# ==========================================================

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "Kamiguchi Tech Manager"
        )

        self.setMinimumSize(1000, 650)
        self.resize(1200, 760)

        self.navigation_buttons = []

        self.setup_ui()

    def setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = self.create_sidebar()

        main_layout.addWidget(sidebar)

        # Área principal
        self.pages = QStackedWidget()

        self.pages.setStyleSheet(
            "QStackedWidget { background-color: #F3F6FA; }"
        )

        self.pages.addWidget(DashboardPage())

        # Tela funcional de clientes
        self.pages.addWidget(CustomerPage())

        #  Tela Equipamentos
        self.pages.addWidget(DevicePage())

        #Tela de Ordens de Serviço
        self.pages.addWidget(ServiceOrderPage())

        for page in (FinancePage, DocumentsPage, BackupPage, SettingsPage, CatalogPage):
            self.pages.addWidget(page())

        main_layout.addWidget(
            self.pages,
            stretch=1
        )

        self.change_page(0)

    # ------------------------------------------------------
    # CRIAÇÃO DO MENU LATERAL
    # ------------------------------------------------------

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 25, 15, 20)
        layout.setSpacing(8)

        # Logo
        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(10)

        logo_icon = QLabel()
        logo_icon.setFixedSize(54, 54)
        logo_icon.setPixmap(QPixmap(str(asset_path("logo.jpg"))).scaled(
            54, 54, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation))

        brand_layout = QVBoxLayout()
        brand_layout.setSpacing(2)

        brand_name = QLabel("KAMIGUCHI")
        brand_name.setObjectName("BrandName")

        brand_subtitle = QLabel("TECH MANAGER")
        brand_subtitle.setObjectName("BrandSubtitle")

        brand_layout.addWidget(brand_name)
        brand_layout.addWidget(brand_subtitle)

        logo_layout.addWidget(logo_icon)
        logo_layout.addLayout(brand_layout)
        logo_layout.addStretch()

        layout.addLayout(logo_layout)
        layout.addSpacing(35)

        # Navegação
        menu_label = QLabel("MENU PRINCIPAL")

        menu_label.setStyleSheet(
            "color: #718A9E;"
            "font-size: 10px;"
            "font-weight: bold;"
            "padding-left: 10px;"
        )

        layout.addWidget(menu_label)
        layout.addSpacing(8)

        menu_items = [
            ("▦   Visão geral", 0),
            ("♙   Clientes", 1),
            ("▣   Equipamentos", 2),
            ("▤   Ordens de serviço", 3),
            ("R$   Financeiro", 4),
            ("▧   Documentos", 5),
            ("☁   Backup", 6),
            ("⚙   Configurações", 7),
            ("Catálogo de serviços", 8)
        ]

        for text, index in menu_items:

            button = QPushButton(text)
            button.setObjectName("NavButton")

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, i=index:
                self.change_page(i)
            )

            self.navigation_buttons.append(button)

            layout.addWidget(button)

        layout.addStretch()

        footer = QLabel(
            "KAMIGUCHI TECH\n"
            "Versão 0.3.3"
        )

        footer.setObjectName("Footer")

        footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(footer)

        return sidebar

    # ------------------------------------------------------
    # NAVEGAÇÃO ENTRE AS TELAS
    # ------------------------------------------------------

    def change_page(self, index):

        if not 0 <= index < self.pages.count():
            return

        self.pages.setCurrentIndex(index)
        page = self.pages.currentWidget()
        if isinstance(page, (FinancePage, DashboardPage)):
            page.run(page.refresh)
        elif isinstance(page, DocumentsPage):
            page.run(page.refresh_orders)

        for button_index, button in enumerate(
            self.navigation_buttons
        ):

            button.setProperty(
                "active",
                button_index == index
            )

            button.style().unpolish(button)
            button.style().polish(button)


# ==========================================================
# INICIALIZAÇÃO DA APLICAÇÃO
# ==========================================================

def main():

    # Garante que as tabelas dos modelos estejam registradas
    # e criadas antes de abrir a interface.
    Base.metadata.create_all(bind=engine)

    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(asset_path("app.ico"))))

    app.setApplicationName(
        "Kamiguchi Tech Manager"
    )

    app.setFont(
        QFont("Segoe UI", 10)
    )

    app.setStyleSheet(APP_STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
