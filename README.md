# Sistema de Controle de Vendas de Ingressos para Teatro

Sistema web desenvolvido em Python/Django para gerenciamento de vendas de ingressos de teatro, com controle de poltronas, sessões e relatórios estatísticos.

## Funcionalidades

### Compra de Ingressos
- Validação de CPF brasileiro
- Seleção de peça teatral
- Escolha de sessão (Manhã, Tarde ou Noite)
- Seleção de área e poltrona específica
- Verificação de disponibilidade em tempo real
- Geração automática de comprovante
- Exportação de comprovante em PDF

### Relatórios e Estatísticas
- Peças com maior e menor número de vendas
- Sessões com maior e menor ocupação
- Combinação peça/sessão mais e menos lucrativa
- Receita média por peça
- Receita total e quantidade de ingressos vendidos

### Painel Administrativo
- Gerenciamento completo de peças, sessões, áreas e poltronas
- Visualização de compras e ingressos
- Interface intuitiva do Django Admin

## Estrutura do Teatro

O teatro possui a seguinte configuração:

| Área | Poltronas | Preço (R$) |
|------|-----------|------------|
| Plateia A | 25 | 40,00 |
| Plateia B | 100 | 60,00 |
| Frisa | 30 (6 frisas × 5) | 120,00 |
| Camarote | 50 (5 camarotes × 10) | 80,00 |
| Balcão Nobre | 50 | 250,00 |
| **Total** | **255** | - |

## Tecnologias Utilizadas

- Python 3.11+
- Django 4.2
- Bootstrap 5.3
- ReportLab (geração de PDFs)
- Django LocalFlavor (validação de CPF)
- SQLite (banco de dados)

## Instalação

### 1. Pré-requisitos
- Python 3.11 ou superior
- pip (gerenciador de pacotes Python)

### 2. Clonar o repositório
```bash
git clone <url-do-repositorio>
cd Venda-de-ingressos-de-Teatro
```

### 3. Instalar dependências
```bash
pip install -r requirements.txt
```

### 4. Configurar o banco de dados
```bash
# As migrações já foram aplicadas, mas caso precise executar novamente:
python manage.py migrate

# Inicializar dados padrão (áreas, sessões, poltronas e peças de exemplo)
python manage.py inicializar_dados
```

### 5. Criar superusuário para acessar o admin
```bash
python manage.py createsuperuser
```

### 6. Iniciar o servidor
```bash
python manage.py runserver
```

O sistema estará disponível em: http://localhost:8000/

## Estrutura do Projeto

```
Venda-de-ingressos-de-Teatro/
├── teatro/                 # Configurações do projeto Django
│   ├── settings.py        # Configurações principais
│   ├── urls.py           # URLs principais
│   └── wsgi.py
├── ingressos/             # App principal
│   ├── models.py         # Modelos do banco de dados
│   ├── views.py          # Views do sistema
│   ├── forms.py          # Formulários
│   ├── admin.py          # Configuração do admin
│   ├── urls.py           # URLs do app
│   ├── templates/        # Templates HTML
│   │   └── ingressos/
│   │       ├── base.html
│   │       ├── home.html
│   │       ├── comprar_ingresso.html
│   │       ├── selecionar_poltrona.html
│   │       ├── confirmar_compra.html
│   │       ├── comprovante.html
│   │       └── relatorios.html
│   └── management/       # Comandos personalizados
│       └── commands/
│           └── inicializar_dados.py
├── manage.py             # Gerenciador Django
├── requirements.txt      # Dependências
└── README.md            # Este arquivo
```

## Uso do Sistema

### Acesso ao Sistema Principal
1. Acesse: http://localhost:8000/
2. Na página inicial, você pode:
   - Comprar ingressos
   - Visualizar relatórios
   - Ver peças em cartaz

### Processo de Compra
1. Clique em "Comprar Ingresso"
2. Preencha o CPF (formato: 000.000.000-00)
3. Selecione a peça, sessão e área desejada
4. Escolha uma poltrona disponível (verdes)
5. Confirme os dados da compra
6. Receba o comprovante (pode ser impresso ou baixado em PDF)

### Painel Administrativo
1. Acesse: http://localhost:8000/admin
2. Faça login com o superusuário criado
3. Gerencie:
   - Peças teatrais
   - Sessões
   - Áreas e poltronas
   - Compras e ingressos

### Relatórios
1. Acesse: http://localhost:8000/relatorios/
2. Visualize estatísticas completas de vendas

## Modelos do Banco de Dados

### Peca
- Nome da peça
- Descrição
- Duração (em minutos)
- Status (ativa/inativa)

### Sessao
- Período (Manhã, Tarde, Noite)
- Horário de início

### Area
- Nome da área
- Preço do ingresso
- Capacidade total

### Poltrona
- Área associada
- Número da poltrona

### Compra
- CPF do comprador
- Data e hora da compra

### Ingresso
- Compra associada
- Peça
- Sessão
- Poltrona
- Valor pago
- Código único

## Validações

- CPF deve ser válido (validação brasileira)
- Poltrona não pode ser vendida duas vezes para a mesma peça/sessão
- Verificação de disponibilidade em tempo real
- Formulários com validação de campos obrigatórios

## Comandos Úteis

### Inicializar dados do sistema
```bash
python manage.py inicializar_dados
```

### Criar novo superusuário
```bash
python manage.py createsuperuser
```

### Acessar shell do Django
```bash
python manage.py shell
```

### Fazer backup do banco de dados
```bash
cp db.sqlite3 db.sqlite3.backup
```

## Recursos Implementados

✅ Sistema completo de compra de ingressos
✅ Validação de CPF brasileiro
✅ Seleção visual de poltronas
✅ Verificação de disponibilidade
✅ Geração de comprovantes HTML e PDF
✅ Relatórios estatísticos completos
✅ Interface responsiva (Bootstrap 5)
✅ Painel administrativo completo
✅ Sistema de sessões (Manhã, Tarde, Noite)
✅ Múltiplas áreas com preços diferenciados
✅ Controle de 255 poltronas

## Melhorias Futuras

- Sistema de autenticação de usuários
- Histórico de compras por CPF
- Filtros avançados nos relatórios
- Gráficos interativos
- Sistema de e-mail para envio de comprovantes
- API REST para integração externa
- Sistema de desconto e promoções
- Reserva temporária de poltronas

## Licença

Este projeto foi desenvolvido para fins educacionais.

## Autor

Sistema desenvolvido para gerenciamento de teatro.

## Suporte

Para dúvidas ou problemas, consulte a documentação do Django: https://docs.djangoproject.com/
