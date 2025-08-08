from django.contrib import admin
from .models import Agendamento

@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'data', 'hora', 'email', 'telefone')
    list_filter = ('data',)
    search_fields = ('nome', 'email')