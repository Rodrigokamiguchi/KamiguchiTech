from PySide6.QtWidgets import (QWidget,QVBoxLayout,QFormLayout,QLabel,QPushButton,QComboBox,QLineEdit,QCheckBox,QTableWidget,QTableWidgetItem,QFileDialog,QMessageBox,QInputDialog,QTabWidget)
from sqlalchemy import select
from core.database import SessionLocal
from models import ServiceOrder, Customer, Device
from models.finance import Quote, Ledger, CatalogItem, Setting
from services.finance import cents,money,quote_save,entries,totals,add_entry,settings
from services.backup import backup,decrypt_backup

class Page(QWidget):
    def __init__(self,title):
        super().__init__(); self.layout=QVBoxLayout(self); label=QLabel(title); label.setObjectName('PageTitle'); self.layout.addWidget(label)
    def button(self,title,fn):
        b=QPushButton(title); b.clicked.connect(lambda: self.run(fn)); self.layout.addWidget(b); return b
    def run(self,fn):
        try: fn()
        except Exception as e: QMessageBox.warning(self,'Atenção',str(e))
    def order_picker(self):
        self.orders=QComboBox(); self.layout.addWidget(self.orders); self.refresh_orders()
    def refresh_orders(self):
        old=self.orders.currentData(); self.orders.blockSignals(True); self.orders.clear()
        with SessionLocal() as s:
            for o in s.scalars(select(ServiceOrder).order_by(ServiceOrder.id.desc())): self.orders.addItem(f"{o.order_code} | {o.protocol}",o.id)
        i=self.orders.findData(old); self.orders.setCurrentIndex(max(0,i)); self.orders.blockSignals(False)
    def oid(self):
        oid=self.orders.currentData()
        if oid is None: raise ValueError('Cadastre uma OS primeiro.')
        return oid
    def table(self,headers):
        t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers); t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers); t.horizontalHeader().setStretchLastSection(True); self.layout.addWidget(t,1); return t
    def fill(self,t,rows):
        t.setRowCount(len(rows))
        for i,row in enumerate(rows):
            for j,v in enumerate(row): t.setItem(i,j,QTableWidgetItem(str(v)))

class FinancePage(Page):
    def __init__(self):
        super().__init__('Financeiro'); self.order_picker(); self.button('Atualizar ordens',self.refresh)
        form=QFormLayout(); self.fields=[QLineEdit('0') for _ in range(4)]
        for name,field in zip(['Mão de obra','Peças / licenças / transporte','Diagnóstico','Abatimento'],self.fields): form.addRow(name,field)
        self.notes=QLineEdit(); form.addRow('Descrição do orçamento',self.notes); self.approved=QCheckBox('Aprovado pelo cliente'); form.addRow(self.approved); self.layout.addLayout(form); self.button('Salvar orçamento',self.save)
        self.summary=QLabel(); self.layout.addWidget(self.summary)
        f=QFormLayout(); self.kind=QComboBox(); self.kind.addItems(['Pagamento','Despesa','Reembolso']); self.amount=QLineEdit(); self.desc=QLineEdit(); f.addRow('Tipo',self.kind); f.addRow('Valor',self.amount); f.addRow('Descrição / forma de pagamento',self.desc); self.layout.addLayout(f); self.button('Registrar lançamento',self.post)
        self.history=self.table(['ID','Tipo','Valor','Descrição','Data']); self.orders.currentIndexChanged.connect(lambda:self.run(self.load)); self.load()
    def refresh(self): self.refresh_orders(); self.load()
    def save(self): quote_save(self.oid(),*[f.text() for f in self.fields],self.approved.isChecked(),self.notes.text()); self.load()
    def post(self): add_entry(self.oid(),self.kind.currentText(),self.amount.text(),self.desc.text()); self.amount.clear(); self.desc.clear(); self.load()
    def load(self):
        oid=self.orders.currentData()
        with SessionLocal() as s: q=s.scalar(select(Quote).where(Quote.order_id==oid)) if oid else None
        for f,k in zip(self.fields,['labor','parts','diagnostic','credit']): f.setText(str(getattr(q,k,0)/100)); f.setReadOnly(bool(q and q.approved))
        self.notes.setText(q.notes if q else ''); self.notes.setReadOnly(bool(q and q.approved)); self.approved.setChecked(bool(q and q.approved)); self.approved.setEnabled(not(q and q.approved))
        rows=entries(oid) if oid else []; paid,expense,net=totals(rows); total=q.total if q else 0
        self.summary.setText(f'Orçamento: {money(total)} | Recebido líquido: {money(paid)} | Saldo: {money(total-paid)} | Despesas: {money(expense)} | Resultado de caixa: {money(net)}')
        self.fill(self.history,[(r.id,r.kind,money(r.cents),r.description,r.date) for r in rows])

class CatalogPage(Page):
    def __init__(self):
        super().__init__('Catálogo de serviços'); f=QFormLayout(); self.name=QLineEdit(); self.price=QLineEdit(); f.addRow('Serviço',self.name); f.addRow('Preço',self.price); self.layout.addLayout(f); self.button('Cadastrar / atualizar pelo nome',self.save); self.t=self.table(['Serviço','Preço']); self.load()
    def save(self):
        name=self.name.text().strip(); price=cents(self.price.text())
        if not name: raise ValueError('Informe o serviço.')
        with SessionLocal.begin() as s:
            item=s.scalar(select(CatalogItem).where(CatalogItem.name==name))
            if item: item.cents=price
            else: s.add(CatalogItem(name=name,cents=price))
        self.load()
    def load(self):
        with SessionLocal() as s: self.fill(self.t,[(r.name,money(r.cents)) for r in s.scalars(select(CatalogItem).order_by(CatalogItem.name))])

class DocumentsPage(Page):
    def __init__(self):
        super().__init__('Documentos e relatórios'); self.order_picker(); self.button('Atualizar ordens',self.refresh_orders)
        for title in ['Orçamento','Recibo','Relatório técnico','Relatório completo']: self.button('Gerar PDF — '+title,lambda title=title:self.pdf(title))
        self.button('Exportar financeiro para Excel',self.excel); self.layout.addStretch()
    def pdf(self,title):
        from services.documents import make_pdf
        oid=self.oid(); path,_=QFileDialog.getSaveFileName(self,'Salvar PDF',title+'.pdf','PDF (*.pdf)')
        if path: make_pdf(oid,title,path)
    def excel(self):
        from services.documents import export_excel
        path,_=QFileDialog.getSaveFileName(self,'Salvar relatório','financeiro.xlsx','Excel (*.xlsx)')
        if path: export_excel(path)

class BackupPage(Page):
    def __init__(self):
        super().__init__('Backup criptografado'); self.layout.addWidget(QLabel('Escolha uma pasta local ou sincronizada (OneDrive, por exemplo). Guarde a senha separadamente.')); self.button('Criar backup',self.create); self.button('Extrair backup para novo arquivo SQLite',self.restore); self.layout.addStretch()
    def password(self):
        p,ok=QInputDialog.getText(self,'Senha','Senha do backup:',QLineEdit.EchoMode.Password); return p if ok else None
    def create(self):
        path,_=QFileDialog.getSaveFileName(self,'Novo backup','kamiguchi.ktbackup','Backup (*.ktbackup)')
        if path:
            p=self.password()
            if p is not None: backup(path,p); QMessageBox.information(self,'Backup','Backup criado.')
    def restore(self):
        source,_=QFileDialog.getOpenFileName(self,'Abrir backup','','Backup (*.ktbackup)')
        if not source:return
        path,_=QFileDialog.getSaveFileName(self,'Extrair para arquivo novo','restaurado.db','SQLite (*.db)')
        if path:
            p=self.password()
            if p is not None: decrypt_backup(source,path,p); QMessageBox.information(self,'Backup','Arquivo extraído. Feche o sistema antes de restaurar manualmente.')

class SettingsPage(Page):
    def __init__(self):
        super().__init__('Configurações'); f=QFormLayout(); values=settings(); self.fields={}
        for k,label,default in [('name','Empresa','Kamiguchi Tech'),('phone','Telefone',''),('email','E-mail',''),('address','Endereço',''),('document','CPF/CNPJ','')]:
            self.fields[k]=QLineEdit(values.get(k,default)); f.addRow(label,self.fields[k])
        self.layout.addLayout(f); self.button('Salvar configurações',self.save); self.layout.addStretch()
    def save(self):
        with SessionLocal.begin() as s:
            for k,f in self.fields.items(): s.merge(Setting(key=k,value=f.text().strip()))
        QMessageBox.information(self,'Configurações','Dados salvos.')

class OverviewPage(Page):
    def __init__(self):
        super().__init__('Visão geral'); self.button('Atualizar indicadores',self.refresh); self.t=self.table(['Indicador','Valor']); self.refresh()
    def refresh(self):
        with SessionLocal() as s:
            orders=list(s.scalars(select(ServiceOrder))); rows=list(s.scalars(select(Ledger))); paid,expense,net=totals(rows)
            self.fill(self.t,[('Clientes',len(list(s.scalars(select(Customer))))),('Equipamentos',len(list(s.scalars(select(Device))))),('Ordens de serviço',len(orders)),('Recebimentos líquidos',money(paid)),('Despesas',money(expense)),('Resultado de caixa',money(net))]+[(status,sum(o.status==status for o in orders)) for status in sorted({o.status for o in orders})])
