from datetime import datetime
from decimal import Decimal, InvalidOperation
from sqlalchemy import select
from core.database import SessionLocal
from models.finance import Quote, Ledger, CatalogItem, Setting
from models.service_order import ServiceOrder, OrderStatus

def cents(value):
    try:
        n = Decimal(str(value).replace(',', '.'))
        if not n.is_finite() or n < 0 or n > 10000000 or n != n.quantize(Decimal('.01')):
            raise ValueError()
        return int(n * 100)
    except (InvalidOperation, ValueError):
        raise ValueError('Informe um valor monetário válido, com até duas casas decimais.')

def money(n):
    return 'R$ ' + f'{n/100:,.2f}'.replace(',', '_').replace('.', ',').replace('_', '.')

def quote_save(oid, labor, parts, diagnostic, credit, approved, notes):
    values = [cents(v) for v in (labor, parts, diagnostic, credit)]
    if values[3] > min(values[0], values[2]) or (values[3] and not approved):
        raise ValueError('Abatimento exige aprovação e não pode superar diagnóstico ou mão de obra.')
    with SessionLocal.begin() as s:
        order = s.get(ServiceOrder, oid)
        if not order or order.status in OrderStatus.CLOSED:
            raise ValueError('OS encerrada ou inexistente.')
        q = s.scalar(select(Quote).where(Quote.order_id == oid))
        if q and q.approved:
            raise ValueError('Orçamento aprovado não pode ser sobrescrito.')
        if not q:
            q = Quote(order_id=oid); s.add(q)
        q.labor,q.parts,q.diagnostic,q.credit = values
        q.approved,q.notes = approved,notes

def entries(oid):
    with SessionLocal() as s:
        return list(s.scalars(select(Ledger).where(Ledger.order_id==oid).order_by(Ledger.id)))

def totals(rows):
    paid=sum(r.cents for r in rows if r.kind=='Pagamento')
    refund=sum(r.cents for r in rows if r.kind=='Reembolso')
    expense=sum(r.cents for r in rows if r.kind=='Despesa')
    return paid-refund, expense, paid-refund-expense

def add_entry(oid, kind, value, description):
    amount=cents(value)
    if not amount or not description.strip() or kind not in ('Pagamento','Despesa','Reembolso'):
        raise ValueError('Informe tipo, valor positivo e descrição.')
    with SessionLocal.begin() as s:
        if not s.get(ServiceOrder,oid): raise ValueError('OS inexistente.')
        rows=list(s.scalars(select(Ledger).where(Ledger.order_id==oid)))
        if kind=='Reembolso' and amount>totals(rows)[0]: raise ValueError('Reembolso supera recebimentos líquidos.')
        s.add(Ledger(order_id=oid,kind=kind,cents=amount,description=description.strip(),date=datetime.now().isoformat(timespec='seconds')))

def settings():
    with SessionLocal() as s:
        values = {r.key:r.value for r in s.scalars(select(Setting))}
    if not values.get("name") or values["name"].strip().casefold() == "kamiguchi técnica":
        values["name"] = "Kamiguchi Tech"
    return values
