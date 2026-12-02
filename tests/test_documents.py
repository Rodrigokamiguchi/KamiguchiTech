import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Customer, Device, ServiceOrder
from models.finance import Quote, Ledger
from services.documents import make_pdf

class DocumentTest(unittest.TestCase):
    def test_four_documents(self):
        engine=create_engine('sqlite:///:memory:'); Base.metadata.create_all(engine)
        sessions=sessionmaker(bind=engine,expire_on_commit=False)
        with sessions.begin() as s:
            c=Customer(full_name='Cliente de exemplo',phone='(61) 0000-0000',email='cliente@example.com',address='Brasília - DF'); s.add(c); s.flush()
            d=Device(customer_id=c.id,category='Notebook',manufacturer='Acer',model='Aspire'); s.add(d); s.flush()
            o=ServiceOrder(customer_id=c.id,device_id=d.id,reported_problem='Lentidão na inicialização',order_code='KT-EXEMPLO'); s.add(o); s.flush(); oid=o.id
            s.add(Quote(order_id=oid,labor=12000,parts=0,diagnostic=3500,credit=3500,approved=True,notes='Limpeza e otimização'))
            s.add(Ledger(order_id=oid,kind='Pagamento',cents=12000,description='PIX',date='2026-12-02T17:00:00'))
        with TemporaryDirectory() as tmp, patch('services.documents.SessionLocal',sessions), patch('services.documents.settings',return_value={'name':'Kamiguchi Tech'}):
            for title in ('Orçamento','Recibo','Relatório técnico','Relatório completo'):
                path=Path(tmp)/(title+'.pdf'); make_pdf(oid,title,path); self.assertTrue(path.read_bytes().startswith(b'%PDF'))
        engine.dispose()
