from xml.sax.saxutils import escape
from datetime import datetime, timezone
from sqlalchemy import select
from core.database import SessionLocal
from core.brand import asset_path
from models import ServiceOrder, Customer, Device
from models.finance import Quote, Ledger
from models.service_order import OrderStatus, ServiceOrderStatusHistory
from models.service_order_details import ServiceOrderDiagnosis, ServiceProcedure, ServiceTest, TestStatus
from services.finance import money, settings

def make_pdf(oid, title, path):
    if title not in ("Orçamento", "Recibo", "Relatório técnico", "Relatório completo"):
        raise ValueError("Tipo de documento inválido.")
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    navy = colors.HexColor('#081B2D'); cyan = colors.HexColor('#007D99'); pale = colors.HexColor('#EEF5F8')
    styles = {k: ParagraphStyle(k, fontName=font, fontSize=size, leading=leading, textColor=color, spaceAfter=4) for k,font,size,leading,color in [
        ('body','Helvetica',10,14,navy), ('small','Helvetica',9,12,navy), ('head','Helvetica-Bold',12,16,cyan), ('title','Helvetica-Bold',22,26,navy), ('white','Helvetica-Bold',10,14,colors.white)]}
    story=[]; width=A4[0]-84
    def p(value, style='body'):
        return Paragraph(escape(str(value if value not in (None,'') else 'Não informado')).replace('\n','<br/>'),styles[style])
    def line(value,style='body'): story.append(p(value,style))
    def section(value): story.extend([Spacer(1,12),p(value,'head')])
    def field(label,value):
        story.append(Paragraph('<b>'+escape(label)+':</b> '+escape(str(value if value not in (None,'') else 'Não informado')).replace('\n','<br/>'),styles['body']))
    def table(headers, rows, widths):
        t=Table([[p(x,'white') for x in headers]]+[[p(x,'small') for x in row] for row in rows],colWidths=widths,repeatRows=1,splitByRow=1,splitInRow=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[pale,colors.white]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)])); story.append(t)
    def dt(v):
        if not v: return 'Não informado'
        if isinstance(v,str):
            try: return datetime.fromisoformat(v).strftime('%d/%m/%Y %H:%M')
            except ValueError: return v
        if isinstance(v,datetime): return (v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v).astimezone().strftime('%d/%m/%Y %H:%M')
        return v.strftime('%d/%m/%Y')
    cfg=settings(); name=cfg.get('name') or 'Kamiguchi Tech'; issued=datetime.now().strftime('%d/%m/%Y %H:%M')
    logo=Image(str(asset_path('logo.jpg')),width=78,height=78)
    company=[p(name,'head')]+[p(label+': '+(cfg.get(key) or 'Não informado'),'small') for key,label in [('document','CPF/CNPJ'),('phone','Telefone'),('email','E-mail'),('address','Endereço')]]
    h=Table([[logo,company]],colWidths=[90,width-90]); h.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0)])); story.append(h); story.append(Spacer(1,14))
    line('Recibo de pagamentos' if title=='Recibo' else title,'title')
    with SessionLocal() as s:
        o=s.get(ServiceOrder,oid)
        if not o: raise ValueError('OS inexistente.')
        c=s.get(Customer,o.customer_id); d=s.get(Device,o.device_id)
        field('Ordem de serviço',o.order_code); field('Protocolo de atendimento',o.protocol); field('Emissão',issued); field('Situação da OS',OrderStatus.LABELS.get(o.status,o.status))
        section('01  |  Identificação do cliente')
        field('Nome',c.full_name); field('Telefone',c.phone); field('E-mail',c.email); field('Endereço',c.address)
        section('02  |  Equipamento e atendimento')
        field('Equipamento',' / '.join(x for x in [d.category,d.manufacturer,d.model] if x)); field('Número de série',d.serial_number); field('Recebimento',dt(o.received_at)); field('Previsão de conclusão',dt(o.expected_completion_date)); field('Problema informado',o.reported_problem)
        if title=='Orçamento':
            q=s.scalar(select(Quote).where(Quote.order_id==oid))
            if not q: raise ValueError('Orçamento inexistente.')
            section('03  |  Composição do orçamento')
            table(['Descrição','Valor'],[(label,money(value)) for label,value in [('Mão de obra',q.labor),('Peças e outros',q.parts),('Diagnóstico',q.diagnostic),('Abatimento',-q.credit),('TOTAL',q.total)]],[width*.72,width*.28])
            field('Aprovação','Aprovado' if q.approved else 'Pendente de aprovação'); field('Observações do orçamento',q.notes)
            section('Condições comerciais'); line('Mão de obra antecipada após aprovação. Peças, licenças e transporte sujeitos às condições acordadas com o cliente. O abatimento do diagnóstico é apresentado acima.')
            story.append(Spacer(1,20)); line('________________________________________'); line('Assinatura do cliente / responsável','small')
        elif title=='Recibo':
            rows=list(s.scalars(select(Ledger).where(Ledger.order_id==oid,Ledger.kind.in_(['Pagamento','Reembolso'])).order_by(Ledger.id)))
            if not rows: raise ValueError('Nenhum pagamento registrado.')
            section('03  |  Movimentações registradas'); table(['Data','Tipo','Descrição','Valor'],[(dt(r.date),r.kind,r.description,money(r.cents)) for r in rows],[width*.21,width*.18,width*.39,width*.22]); field('Total recebido',money(sum(r.cents for r in rows if r.kind=='Pagamento'))); field('Total reembolsado',money(sum(r.cents for r in rows if r.kind=='Reembolso'))); field('Recebimento líquido',money(sum(r.cents if r.kind=='Pagamento' else -r.cents for r in rows))); line('Este documento resume os pagamentos registrados nesta OS e não substitui documento fiscal.','small'); story.append(Spacer(1,20)); line('________________________________________'); line('Responsável pelo recebimento','small')
        else:
            field('Estado físico',o.physical_condition); field('Acessórios recebidos',o.accessories_received)
            field('Processador',d.processor); field('Memória RAM',d.ram); field('Armazenamento',d.storage); field('Sistema operacional',d.operating_system)
            for cls,label,fields in [(ServiceOrderDiagnosis,'03  |  Diagnósticos',[('Diagnóstico','diagnosis'),('Constatações','findings'),('Recomendações','recommendation'),('Responsável','diagnosed_by'),('Data','diagnosed_at')]),(ServiceProcedure,'04  |  Procedimentos',[('Procedimento','procedure_type'),('Descrição','description'),('Resultado','result'),('Observações','notes'),('Responsável','performed_by'),('Data','performed_at')]),(ServiceTest,'05  |  Testes técnicos',[('Teste','test_name'),('Resultado esperado','expected_result'),('Resultado obtido','actual_result'),('Situação','status'),('Observações','notes'),('Responsável','tested_by'),('Data','tested_at')])]:
                section(label); records=list(s.scalars(select(cls).where(cls.service_order_id==oid).order_by(cls.id)))
                if not records: line('Nenhum registro cadastrado.','small')
                for r in records:
                    line(f'Registro #{r.id}','head')
                    for label,key in fields:
                        v=getattr(r,key); field(label,dt(v) if key.endswith('_at') else TestStatus.LABELS.get(v,v) if key=='status' else v)
                    story.append(Spacer(1,6))
            if title == 'Relatório completo':
                section('06  |  Histórico do atendimento')
                field('Observações de recebimento', o.intake_notes)
                field('Entrega', dt(o.delivered_at)); field('Cancelamento', dt(o.canceled_at))
                history = list(s.scalars(select(ServiceOrderStatusHistory).where(ServiceOrderStatusHistory.service_order_id == oid).order_by(ServiceOrderStatusHistory.changed_at, ServiceOrderStatusHistory.id)))
                if not history: line('Nenhuma alteração de status registrada.')
                for h in history:
                    field('Data', dt(h.changed_at))
                    field('Alteração', f'{OrderStatus.LABELS.get(h.previous_status, h.previous_status or "Inicial")} / {OrderStatus.LABELS.get(h.new_status, h.new_status)}')
                    field('Responsável', h.changed_by)
                    # Motivos internos não são divulgados no documento do cliente.
                    story.append(Spacer(1,5))
                section('07  |  Orçamento')
                q = s.scalar(select(Quote).where(Quote.order_id == oid))
                if q:
                    table(['Descrição','Valor'], [(label,money(value)) for label,value in [('Mão de obra',q.labor),('Peças e outros',q.parts),('Diagnóstico',q.diagnostic),('Abatimento',-q.credit),('TOTAL',q.total)]], [width*.72,width*.28])
                    field('Aprovação','Aprovado' if q.approved else 'Pendente de aprovação')
                    field('Observações do orçamento',q.notes)
                else: line('Nenhum orçamento cadastrado.')
                section('08  |  Pagamentos e reembolsos')
                rows = list(s.scalars(select(Ledger).where(Ledger.order_id == oid, Ledger.kind.in_(['Pagamento','Reembolso'])).order_by(Ledger.id)))
                if rows: table(['Data','Tipo','Descrição','Valor'],[(dt(r.date),r.kind,r.description,money(r.cents)) for r in rows],[width*.21,width*.18,width*.39,width*.22])
                else: line('Nenhum pagamento ou reembolso registrado.')
                paid = sum(r.cents for r in rows if r.kind == 'Pagamento')
                refunded = sum(r.cents for r in rows if r.kind == 'Reembolso')
                field('Total recebido',money(paid)); field('Total reembolsado',money(refunded)); field('Recebimento líquido',money(paid-refunded))
                if q:
                    field('Saldo do orçamento' if q.approved else 'Saldo estimado (orçamento não aprovado)',money(max(0,q.total-paid+refunded)))
                    if paid-refunded > q.total: field('Valor recebido acima do orçamento',money(paid-refunded-q.total))
                else: field('Saldo','Não calculado: orçamento inexistente')
                section('09  |  Condições e assinaturas')
                line('Documento de atendimento e resumo financeiro. Não substitui documento fiscal. A assinatura registra ciência do conteúdo, sem implicar quitação automática.')
                story.append(Spacer(1,20)); line('________________________________________'); line('Cliente / responsável','small')
            story.append(Spacer(1,20)); line('________________________________________'); line('Responsável técnico','small')
    def footer(canvas,doc):
        canvas.setStrokeColor(cyan); canvas.line(42,40,A4[0]-42,40); canvas.setFont('Helvetica',8); canvas.setFillColor(navy); canvas.drawString(42,27,'Kamiguchi Tech | Documento de atendimento'); canvas.drawRightString(A4[0]-42,27,f'Página {doc.page}')
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=36,bottomMargin=55,title=title,author=name).build(story,onFirstPage=footer,onLaterPages=footer)

def export_excel(path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    w=Workbook(); t=w.active; t.title='Lançamentos'; t.append(['OS','Tipo','Valor (R$)','Descrição','Data'])
    with SessionLocal() as s:
        for r in s.scalars(select(Ledger).order_by(Ledger.id)):
            t.append([s.get(ServiceOrder,r.order_id).order_code,r.kind,r.cents/100,r.description,r.date]); t.cell(t.max_row,3).number_format='"R$" #,##0.00'
            if r.description.startswith(('=','+','-','@')): t.cell(t.max_row,4).data_type='s'
    for c in t[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='081B2D')
    for col,width in zip('ABCDE',[22,20,18,55,25]): t.column_dimensions[col].width=width
    t.freeze_panes='A2'; t.auto_filter.ref=t.dimensions; w.save(path)
