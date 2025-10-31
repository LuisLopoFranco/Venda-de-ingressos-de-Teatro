from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count, Sum, Q, Avg
from django.http import HttpResponse
from .models import Peca, Sessao, Area, Poltrona, Compra, Ingresso
from .forms import CompraForm, IngressoForm
from decimal import Decimal
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from io import BytesIO


def home(request):
    """Página inicial com links para compra e relatórios"""
    pecas_ativas = Peca.objects.filter(ativa=True)
    context = {
        'pecas_ativas': pecas_ativas,
    }
    return render(request, 'ingressos/home.html', context)


def comprar_ingresso(request):
    """View para iniciar a compra de ingresso"""
    if request.method == 'POST':
        form = CompraForm(request.POST)
        if form.is_valid():
            cpf = form.cleaned_data['cpf']
            peca = form.cleaned_data['peca']
            sessao = form.cleaned_data['sessao']
            area = form.cleaned_data['area']

            # Armazenar dados na sessão
            request.session['compra_data'] = {
                'cpf': cpf,
                'peca_id': peca.id,
                'sessao_id': sessao.id,
                'area_id': area.id,
            }

            return redirect('selecionar_poltrona')
    else:
        form = CompraForm()

    context = {
        'form': form,
    }
    return render(request, 'ingressos/comprar_ingresso.html', context)


def selecionar_poltrona(request):
    """View para selecionar poltrona disponível"""
    compra_data = request.session.get('compra_data')

    if not compra_data:
        messages.error(request, 'Dados da compra não encontrados. Por favor, inicie uma nova compra.')
        return redirect('comprar_ingresso')

    peca = get_object_or_404(Peca, id=compra_data['peca_id'])
    sessao = get_object_or_404(Sessao, id=compra_data['sessao_id'])
    area = get_object_or_404(Area, id=compra_data['area_id'])

    # Buscar poltronas da área
    poltronas = Poltrona.objects.filter(area=area)

    # Buscar poltronas já ocupadas para essa peça e sessão
    poltronas_ocupadas = Ingresso.objects.filter(
        peca=peca,
        sessao=sessao,
        poltrona__area=area
    ).values_list('poltrona_id', flat=True)

    # Marcar poltronas disponíveis
    poltronas_disponiveis = poltronas.exclude(id__in=poltronas_ocupadas)

    if request.method == 'POST':
        poltrona_id = request.POST.get('poltrona_id')
        poltrona = get_object_or_404(Poltrona, id=poltrona_id)

        # Verificar se poltrona está disponível
        if Ingresso.objects.filter(peca=peca, sessao=sessao, poltrona=poltrona).exists():
            messages.error(request, 'Esta poltrona já está ocupada. Por favor, selecione outra.')
            return redirect('selecionar_poltrona')

        # Adicionar poltrona à sessão
        request.session['compra_data']['poltrona_id'] = poltrona.id
        return redirect('confirmar_compra')

    context = {
        'peca': peca,
        'sessao': sessao,
        'area': area,
        'poltronas_disponiveis': poltronas_disponiveis,
        'poltronas_ocupadas': poltronas_ocupadas,
        'total_poltronas': poltronas.count(),
        'disponiveis': poltronas_disponiveis.count(),
    }
    return render(request, 'ingressos/selecionar_poltrona.html', context)


def confirmar_compra(request):
    """View para confirmar a compra"""
    compra_data = request.session.get('compra_data')

    if not compra_data or 'poltrona_id' not in compra_data:
        messages.error(request, 'Dados da compra incompletos. Por favor, inicie uma nova compra.')
        return redirect('comprar_ingresso')

    cpf = compra_data['cpf']
    peca = get_object_or_404(Peca, id=compra_data['peca_id'])
    sessao = get_object_or_404(Sessao, id=compra_data['sessao_id'])
    area = get_object_or_404(Area, id=compra_data['area_id'])
    poltrona = get_object_or_404(Poltrona, id=compra_data['poltrona_id'])

    if request.method == 'POST':
        # Verificar novamente disponibilidade
        if Ingresso.objects.filter(peca=peca, sessao=sessao, poltrona=poltrona).exists():
            messages.error(request, 'Desculpe, esta poltrona foi vendida enquanto você processava a compra.')
            del request.session['compra_data']['poltrona_id']
            return redirect('selecionar_poltrona')

        # Criar a compra
        compra = Compra.objects.create(cpf=cpf)

        # Criar o ingresso
        ingresso = Ingresso.objects.create(
            compra=compra,
            peca=peca,
            sessao=sessao,
            poltrona=poltrona,
        )

        # Limpar dados da sessão
        del request.session['compra_data']

        messages.success(request, 'Compra realizada com sucesso!')
        return redirect('comprovante', ingresso_id=ingresso.id)

    context = {
        'cpf': cpf,
        'peca': peca,
        'sessao': sessao,
        'area': area,
        'poltrona': poltrona,
        'valor': area.preco,
    }
    return render(request, 'ingressos/confirmar_compra.html', context)


def comprovante(request, ingresso_id):
    """View para exibir o comprovante do ingresso"""
    ingresso = get_object_or_404(Ingresso, id=ingresso_id)

    context = {
        'ingresso': ingresso,
    }
    return render(request, 'ingressos/comprovante.html', context)


def comprovante_pdf(request, ingresso_id):
    """Gera comprovante em PDF"""
    ingresso = get_object_or_404(Ingresso, id=ingresso_id)

    # Criar buffer
    buffer = BytesIO()

    # Criar documento PDF
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=TA_CENTER,
    )

    # Título
    title = Paragraph("COMPROVANTE DE INGRESSO", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.3 * inch))

    # Dados do ingresso
    data = [
        ['Código:', ingresso.codigo],
        ['CPF:', ingresso.compra.cpf],
        ['Peça:', ingresso.peca.nome],
        ['Sessão:', ingresso.sessao.get_periodo_display()],
        ['Área:', ingresso.poltrona.area.get_nome_display()],
        ['Poltrona:', ingresso.poltrona.numero],
        ['Valor:', f'R$ {ingresso.valor_pago:.2f}'],
        ['Data da Compra:', ingresso.compra.data_hora_compra.strftime('%d/%m/%Y %H:%M')],
    ]

    # Criar tabela
    table = Table(data, colWidths=[2 * inch, 4 * inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
        ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 0.5 * inch))

    # Mensagem de rodapé
    footer = Paragraph(
        "Apresente este comprovante na entrada do teatro.",
        styles['Normal']
    )
    elements.append(footer)

    # Construir PDF
    doc.build(elements)

    # Obter valor do buffer
    pdf = buffer.getvalue()
    buffer.close()

    # Criar resposta
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ingresso_{ingresso.codigo}.pdf"'
    response.write(pdf)

    return response


def relatorios(request):
    """View para exibir relatórios e estatísticas"""

    # Peças com maior e menor número de ingressos vendidos
    pecas_vendas = Peca.objects.annotate(
        total_vendas=Count('ingressos')
    ).filter(total_vendas__gt=0).order_by('-total_vendas')

    peca_mais_vendida = pecas_vendas.first() if pecas_vendas else None
    peca_menos_vendida = pecas_vendas.last() if pecas_vendas else None

    # Sessões com maior e menor taxa de ocupação
    sessoes_ocupacao = Sessao.objects.annotate(
        total_vendas=Count('ingressos')
    ).order_by('-total_vendas')

    sessao_mais_ocupada = sessoes_ocupacao.first() if sessoes_ocupacao else None
    sessao_menos_ocupada = sessoes_ocupacao.last() if sessoes_ocupacao.filter(total_vendas__gt=0) else None

    # Combinação peça/sessão mais e menos lucrativa
    from django.db.models import F

    combinacoes = Ingresso.objects.values(
        'peca__nome', 'sessao__periodo'
    ).annotate(
        receita_total=Sum('valor_pago'),
        total_ingressos=Count('id')
    ).order_by('-receita_total')

    combinacao_mais_lucrativa = combinacoes.first() if combinacoes else None
    combinacao_menos_lucrativa = combinacoes.last() if combinacoes else None

    # Lucro médio por peça
    lucro_por_peca = Peca.objects.annotate(
        receita_total=Sum('ingressos__valor_pago'),
        total_ingressos=Count('ingressos')
    ).filter(receita_total__gt=0)

    # Calcular lucro médio geral
    if lucro_por_peca.exists():
        lucro_medio_geral = lucro_por_peca.aggregate(
            media=Avg('receita_total')
        )['media']
    else:
        lucro_medio_geral = 0

    # Estatísticas gerais
    total_ingressos_vendidos = Ingresso.objects.count()
    receita_total_geral = Ingresso.objects.aggregate(
        total=Sum('valor_pago')
    )['total'] or Decimal('0.00')

    context = {
        'peca_mais_vendida': peca_mais_vendida,
        'peca_menos_vendida': peca_menos_vendida,
        'sessao_mais_ocupada': sessao_mais_ocupada,
        'sessao_menos_ocupada': sessao_menos_ocupada,
        'combinacao_mais_lucrativa': combinacao_mais_lucrativa,
        'combinacao_menos_lucrativa': combinacao_menos_lucrativa,
        'lucro_por_peca': lucro_por_peca,
        'lucro_medio_geral': lucro_medio_geral,
        'total_ingressos_vendidos': total_ingressos_vendidos,
        'receita_total_geral': receita_total_geral,
    }
    return render(request, 'ingressos/relatorios.html', context)
