from django.db import models
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from localflavor.br.validators import BRCPFValidator
from django.utils import timezone
from decimal import Decimal


class Peca(models.Model):
    """Modelo para representar uma peça teatral"""
    nome = models.CharField(max_length=200, unique=True, verbose_name="Nome da Peça")
    descricao = models.TextField(blank=True, verbose_name="Descrição")
    duracao = models.IntegerField(help_text="Duração em minutos", verbose_name="Duração")
    ativa = models.BooleanField(default=True, verbose_name="Peça Ativa")
    data_cadastro = models.DateTimeField(auto_now_add=True, verbose_name="Data de Cadastro")

    class Meta:
        verbose_name = "Peça"
        verbose_name_plural = "Peças"
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Sessao(models.Model):
    """Modelo para representar as sessões de apresentação"""
    SESSAO_CHOICES = [
        ('MANHA', 'Manhã'),
        ('TARDE', 'Tarde'),
        ('NOITE', 'Noite'),
    ]

    periodo = models.CharField(
        max_length=10,
        choices=SESSAO_CHOICES,
        unique=True,
        verbose_name="Período"
    )
    horario_inicio = models.TimeField(verbose_name="Horário de Início")

    class Meta:
        verbose_name = "Sessão"
        verbose_name_plural = "Sessões"
        ordering = ['horario_inicio']

    def __str__(self):
        return f"{self.get_periodo_display()} - {self.horario_inicio.strftime('%H:%M')}"


class Area(models.Model):
    """Modelo para representar as áreas do teatro"""
    AREA_CHOICES = [
        ('PLATEIA_A', 'Plateia A'),
        ('PLATEIA_B', 'Plateia B'),
        ('FRISA', 'Frisa'),
        ('CAMAROTE', 'Camarote'),
        ('BALCAO_NOBRE', 'Balcão Nobre'),
    ]

    nome = models.CharField(
        max_length=20,
        choices=AREA_CHOICES,
        unique=True,
        verbose_name="Nome da Área"
    )
    preco = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        verbose_name="Preço"
    )
    capacidade_total = models.IntegerField(verbose_name="Capacidade Total")

    class Meta:
        verbose_name = "Área"
        verbose_name_plural = "Áreas"
        ordering = ['preco']

    def __str__(self):
        return f"{self.get_nome_display()} - R$ {self.preco}"


class Poltrona(models.Model):
    """Modelo para representar as poltronas de cada área"""
    area = models.ForeignKey(
        Area,
        on_delete=models.CASCADE,
        related_name='poltronas',
        verbose_name="Área"
    )
    numero = models.CharField(max_length=10, verbose_name="Número da Poltrona")

    class Meta:
        verbose_name = "Poltrona"
        verbose_name_plural = "Poltronas"
        unique_together = ['area', 'numero']
        ordering = ['area', 'numero']

    def __str__(self):
        return f"{self.area.get_nome_display()} - Poltrona {self.numero}"


class Compra(models.Model):
    """Modelo para representar uma compra de ingresso"""
    cpf = models.CharField(
        max_length=14,
        validators=[BRCPFValidator()],
        verbose_name="CPF do Comprador"
    )
    data_hora_compra = models.DateTimeField(
        default=timezone.now,
        verbose_name="Data e Hora da Compra"
    )

    class Meta:
        verbose_name = "Compra"
        verbose_name_plural = "Compras"
        ordering = ['-data_hora_compra']

    def __str__(self):
        return f"Compra {self.id} - CPF: {self.cpf}"

    def total(self):
        """Calcula o valor total da compra"""
        return sum(ingresso.poltrona.area.preco for ingresso in self.ingressos.all())


class Ingresso(models.Model):
    """Modelo para representar um ingresso vendido"""
    compra = models.ForeignKey(
        Compra,
        on_delete=models.CASCADE,
        related_name='ingressos',
        verbose_name="Compra"
    )
    peca = models.ForeignKey(
        Peca,
        on_delete=models.PROTECT,
        related_name='ingressos',
        verbose_name="Peça"
    )
    sessao = models.ForeignKey(
        Sessao,
        on_delete=models.PROTECT,
        related_name='ingressos',
        verbose_name="Sessão"
    )
    poltrona = models.ForeignKey(
        Poltrona,
        on_delete=models.PROTECT,
        related_name='ingressos',
        verbose_name="Poltrona"
    )
    valor_pago = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        verbose_name="Valor Pago"
    )
    codigo = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        verbose_name="Código do Ingresso"
    )

    class Meta:
        verbose_name = "Ingresso"
        verbose_name_plural = "Ingressos"
        unique_together = ['peca', 'sessao', 'poltrona']
        ordering = ['-compra__data_hora_compra']

    def __str__(self):
        return f"Ingresso {self.codigo} - {self.peca.nome}"

    def save(self, *args, **kwargs):
        """Gera código único para o ingresso e define o valor pago"""
        if not self.codigo:
            import random
            import string
            self.codigo = ''.join(random.choices(string.ascii_uppercase + string.digits, k=15))

        if not self.valor_pago:
            self.valor_pago = self.poltrona.area.preco

        super().save(*args, **kwargs)

    def clean(self):
        """Valida se a poltrona está disponível para a sessão e peça"""
        if self.pk is None:  # Apenas para novas instâncias
            if Ingresso.objects.filter(
                peca=self.peca,
                sessao=self.sessao,
                poltrona=self.poltrona
            ).exists():
                raise ValidationError(
                    f'A poltrona {self.poltrona.numero} na área {self.poltrona.area.get_nome_display()} '
                    f'já está ocupada para {self.peca.nome} na sessão {self.sessao.get_periodo_display()}.'
                )
