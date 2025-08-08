from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta, datetime, time
from django.db import models
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

class Agendamento(models.Model):
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('aceito', 'Aceito'),
        ('recusado', 'Recusado'),
    ]
    
    nome = models.CharField(max_length=255, blank=False)
    email = models.EmailField(blank=False)
    telefone = models.CharField(max_length=15, blank=False)
    data = models.DateField(blank=False)
    hora = models.TimeField(blank=False)
    mensagem = models.TextField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pendente'
    )

    class Meta:
        db_table = 'agendamento'

    def clean(self):
        super().clean()
        
        if not self.data or not self.hora:
            return

        data_hora = datetime.combine(self.data, self.hora)
        
        if self.status == 'pendente':
            if data_hora < datetime.now():
                raise ValidationError("Não é possível agendar para datas/horas passadas.")
            
        elif self.status == 'aceito':
            if data_hora < datetime.now():
                raise ValidationError("Não é possível aceitar agendamentos passados.")
            
            intervalo_inicio = data_hora - timedelta(minutes=30)
            intervalo_fim = data_hora + timedelta(minutes=30)

            conflitos = Agendamento.objects.filter(
                data=self.data,
                hora__gte=intervalo_inicio.time(),
                hora__lte=intervalo_fim.time(),
                status='aceito'
            ).exclude(pk=self.pk)

            if conflitos.exists():
                raise ValidationError("Já possui reserva aceita neste horário (intervalo de 30 minutos).")

    def save(self, *args, **kwargs):
        # Verifica se o status está sendo alterado
        if self.pk:
            old_status = Agendamento.objects.get(pk=self.pk).status
            status_changed = old_status != self.status
        else:
            status_changed = False
        
        super().save(*args, **kwargs)
        
        # Envia email apenas se o status mudou para aceito
        if status_changed and self.status == 'aceito':
            self._enviar_email_confirmacao()
        elif status_changed and self.status == 'recusado':
            self._enviar_email_recusado()

    def _enviar_email_confirmacao(self):
        """Envia email de confirmação para agendamentos aceitos"""
        subject = 'Confirmação de Agendamento'
        context = {
            'nome': self.nome,
            'data': self.data,
            'hora': self.hora,
            'telefone': self.telefone,
            'mensagem': self.mensagem or 'Nenhuma mensagem adicional'
        }
        
        html_message = render_to_string('agendamento/email_confirmacao_aceito.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [self.email],
            html_message=html_message,
            fail_silently=False
        )

    def _enviar_email_recusado(self):
        """Envia email de notificação para agendamentos recusados"""
        subject = 'Agendamento Recusado'
        context = {
            'nome': self.nome,
            'data': self.data,
            'hora': self.hora,
            'telefone': self.telefone,
            'mensagem': self.mensagem or 'Nenhuma mensagem adicional'
        }
        
        html_message = render_to_string('agendamento/email_confirmacao_recusado.html', context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [self.email],
            html_message=html_message,
            fail_silently=False
        )

    def __str__(self):
        return f"{self.nome} - {self.data} {self.hora} ({self.get_status_display()})"