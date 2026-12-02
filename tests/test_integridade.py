import unittest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch
from models import Base, Customer, Device, ServiceOrder, OrderStatus
from models.service_order_details import TestStatus
from services.service_order_details_service import ServiceOrderDetailsService, TechnicalRecordValidationError
from services.service_order_service import ServiceOrderService, InvalidStatusTransitionError

class IntegrityTest(unittest.TestCase):
    def test_closed_orders(self):
        engine = create_engine('sqlite:///:memory:')
        Base.metadata.create_all(engine)
        sessions = sessionmaker(bind=engine, expire_on_commit=False)
        with sessions.begin() as s:
            c=Customer(full_name='Teste',phone='123'); s.add(c); s.flush()
            d=Device(customer_id=c.id,category='Notebook'); s.add(d); s.flush()
            o=ServiceOrder(customer_id=c.id,device_id=d.id,reported_problem='Lentidão'); s.add(o); s.flush(); oid=o.id
        with patch('services.service_order_details_service.SessionLocal',sessions), patch('services.service_order_service.SessionLocal',sessions):
            t=ServiceOrderDetailsService(); orders=ServiceOrderService()
            d=t.create_diagnosis(oid,'Diagnóstico'); p=t.create_procedure(oid,'Limpeza','Descrição'); r=t.create_test(oid,'Teste',status=TestStatus.PASSED)
            for status in OrderStatus.CLOSED:
                orders.update_status(oid,status)
                for call in [lambda:t.create_diagnosis(oid,'Novo'),lambda:t.create_procedure(oid,'Tipo','Descrição'),lambda:t.create_test(oid,'Novo'),lambda:t.update_diagnosis(d.id,diagnosis='Novo'),lambda:t.update_procedure(p.id,description='Novo'),lambda:t.update_test(r.id,test_name='Novo'),lambda:t.delete_diagnosis(d.id),lambda:t.delete_procedure(p.id),lambda:t.delete_test(r.id)]:
                    with self.assertRaises(TechnicalRecordValidationError): call()
                self.assertEqual(len(t.list_diagnoses(oid)),1)
                self.assertEqual(len(t.list_procedures(oid)),1)
                self.assertEqual(len(t.list_tests(oid)),1)
                with self.assertRaises(InvalidStatusTransitionError): orders.update_status(oid,OrderStatus.PAUSED)
                orders.update_status(oid,OrderStatus.PAUSED,reason='Revisão')
                t.update_diagnosis(d.id,diagnosis='Revisado')
                with sessions() as s:
                    o=s.get(ServiceOrder,oid); self.assertIsNone(o.delivered_at); self.assertIsNone(o.canceled_at)
                self.assertEqual(orders.get_status_history(oid)[-1]['reason'],'Revisão')
        engine.dispose()
