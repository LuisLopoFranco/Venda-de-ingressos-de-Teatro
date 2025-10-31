from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('comprar/', views.comprar_ingresso, name='comprar_ingresso'),
    path('selecionar-poltrona/', views.selecionar_poltrona, name='selecionar_poltrona'),
    path('confirmar/', views.confirmar_compra, name='confirmar_compra'),
    path('comprovante/<int:ingresso_id>/', views.comprovante, name='comprovante'),
    path('comprovante/<int:ingresso_id>/pdf/', views.comprovante_pdf, name='comprovante_pdf'),
    path('relatorios/', views.relatorios, name='relatorios'),
]
