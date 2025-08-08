from django.urls import path
from . import views

urlpatterns = [
    path('inicio/', views.inicio, name='inicio'),
    path('criar/', views.cria_agendamento, name='cria_agendamento'),
    path('agendamentos/', views.lista_agendamentos, name='lista_agendamentos'),
    path('editar/<int:pk>/', views.edita_agendamento, name='edita_agendamento'),
    path('deletar/<int:pk>/', views.deleta_agendamento, name='deleta_agendamento'),
    path('aceitar/<int:pk>/', views.aceitar_agendamento, name='aceitar_agendamento'),
    path('recusar/<int:pk>/', views.recusar_agendamento, name='recusar_agendamento'),
    path('logout/', views.custom_logout, name='custom_logout'),
]