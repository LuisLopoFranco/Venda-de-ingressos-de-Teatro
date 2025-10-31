from django.contrib import admin
from .models import Peca, Sessao, Area, Poltrona, Compra, Ingresso


@admin.register(Peca)
class PecaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'duracao', 'ativa', 'data_cadastro']
    list_filter = ['ativa', 'data_cadastro']
    search_fields = ['nome', 'descricao']
    ordering = ['nome']


@admin.register(Sessao)
class SessaoAdmin(admin.ModelAdmin):
    list_display = ['periodo', 'horario_inicio']
    ordering = ['horario_inicio']


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ['get_nome_display', 'preco', 'capacidade_total']
    ordering = ['preco']

    def get_nome_display(self, obj):
        return obj.get_nome_display()
    get_nome_display.short_description = 'Área'


@admin.register(Poltrona)
class PoltronaAdmin(admin.ModelAdmin):
    list_display = ['area', 'numero']
    list_filter = ['area']
    search_fields = ['numero']
    ordering = ['area', 'numero']


class IngressoInline(admin.TabularInline):
    model = Ingresso
    extra = 0
    readonly_fields = ['codigo', 'valor_pago']
    fields = ['peca', 'sessao', 'poltrona', 'valor_pago', 'codigo']


@admin.register(Compra)
class CompraAdmin(admin.ModelAdmin):
    list_display = ['id', 'cpf', 'data_hora_compra', 'get_total']
    list_filter = ['data_hora_compra']
    search_fields = ['cpf']
    ordering = ['-data_hora_compra']
    inlines = [IngressoInline]

    def get_total(self, obj):
        return f"R$ {obj.total():.2f}"
    get_total.short_description = 'Total'


@admin.register(Ingresso)
class IngressoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'peca', 'sessao', 'poltrona', 'valor_pago', 'get_cpf']
    list_filter = ['peca', 'sessao', 'poltrona__area']
    search_fields = ['codigo', 'compra__cpf']
    readonly_fields = ['codigo', 'valor_pago']
    ordering = ['-compra__data_hora_compra']

    def get_cpf(self, obj):
        return obj.compra.cpf
    get_cpf.short_description = 'CPF do Comprador'
