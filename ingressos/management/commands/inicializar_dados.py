from django.core.management.base import BaseCommand
from django.db import transaction
from ingressos.models import Area, Sessao, Poltrona, Peca
from decimal import Decimal


class Command(BaseCommand):
    help = 'Inicializa o banco de dados com áreas, sessões, poltronas e peças de exemplo'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Iniciando configuração do banco de dados...'))

        with transaction.atomic():
            # Criar ou atualizar Sessões
            self.stdout.write('Criando sessões...')
            sessoes = [
                ('MANHA', '10:00:00'),
                ('TARDE', '15:00:00'),
                ('NOITE', '20:00:00'),
            ]

            for periodo, horario in sessoes:
                sessao, created = Sessao.objects.get_or_create(
                    periodo=periodo,
                    defaults={'horario_inicio': horario}
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'  ✓ Sessão {sessao.get_periodo_display()} criada'))
                else:
                    self.stdout.write(f'  - Sessão {sessao.get_periodo_display()} já existe')

            # Criar ou atualizar Áreas
            self.stdout.write('\nCriando áreas...')
            areas_config = [
                ('PLATEIA_A', Decimal('40.00'), 25),
                ('PLATEIA_B', Decimal('60.00'), 100),
                ('FRISA', Decimal('120.00'), 30),
                ('CAMAROTE', Decimal('80.00'), 50),
                ('BALCAO_NOBRE', Decimal('250.00'), 50),
            ]

            for nome, preco, capacidade in areas_config:
                area, created = Area.objects.get_or_create(
                    nome=nome,
                    defaults={'preco': preco, 'capacidade_total': capacidade}
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(
                        f'  ✓ Área {area.get_nome_display()} criada (R$ {area.preco})'
                    ))

                    # Criar poltronas para a área
                    self.stdout.write(f'    Criando {capacidade} poltronas...')

                    # Lógica especial para Frisas e Camarotes
                    if nome == 'FRISA':
                        # 6 frisas x 5 poltronas = 30
                        for frisa in range(1, 7):
                            for poltrona in range(1, 6):
                                numero = f'F{frisa}-{poltrona}'
                                Poltrona.objects.get_or_create(
                                    area=area,
                                    numero=numero
                                )
                    elif nome == 'CAMAROTE':
                        # 5 camarotes x 10 poltronas = 50
                        for camarote in range(1, 6):
                            for poltrona in range(1, 11):
                                numero = f'C{camarote}-{poltrona}'
                                Poltrona.objects.get_or_create(
                                    area=area,
                                    numero=numero
                                )
                    else:
                        # Poltronas normais numeradas sequencialmente
                        for num in range(1, capacidade + 1):
                            Poltrona.objects.get_or_create(
                                area=area,
                                numero=str(num)
                            )

                    self.stdout.write(self.style.SUCCESS(
                        f'    ✓ {capacidade} poltronas criadas para {area.get_nome_display()}'
                    ))
                else:
                    self.stdout.write(f'  - Área {area.get_nome_display()} já existe')

            # Criar peças de exemplo
            self.stdout.write('\nCriando peças de exemplo...')
            pecas_exemplo = [
                ('Romeu e Julieta', 'Clássico de Shakespeare sobre amor e tragédia', 120),
                ('Hamlet', 'Drama shakespeariano sobre vingança e loucura', 180),
                ('O Auto da Compadecida', 'Comédia brasileira de Ariano Suassuna', 90),
                ('Macbeth', 'Tragédia sobre ambição e poder', 150),
            ]

            for nome, descricao, duracao in pecas_exemplo:
                peca, created = Peca.objects.get_or_create(
                    nome=nome,
                    defaults={
                        'descricao': descricao,
                        'duracao': duracao,
                        'ativa': True
                    }
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'  ✓ Peça "{peca.nome}" criada'))
                else:
                    self.stdout.write(f'  - Peça "{peca.nome}" já existe')

        # Estatísticas finais
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write(self.style.SUCCESS('CONFIGURAÇÃO CONCLUÍDA!'))
        self.stdout.write('=' * 50)
        self.stdout.write(f'\nResumo:')
        self.stdout.write(f'  • Sessões: {Sessao.objects.count()}')
        self.stdout.write(f'  • Áreas: {Area.objects.count()}')
        self.stdout.write(f'  • Poltronas: {Poltrona.objects.count()}')
        self.stdout.write(f'  • Peças: {Peca.objects.count()}')
        self.stdout.write('\n' + self.style.SUCCESS('Sistema pronto para uso!'))
        self.stdout.write('\nPróximos passos:')
        self.stdout.write('  1. Criar superusuário: python manage.py createsuperuser')
        self.stdout.write('  2. Iniciar servidor: python manage.py runserver')
        self.stdout.write('  3. Acessar admin: http://localhost:8000/admin')
        self.stdout.write('  4. Acessar sistema: http://localhost:8000/')
