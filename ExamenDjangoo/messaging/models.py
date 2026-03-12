from django.db import models
from django.conf import settings
from django.utils import timezone


class Conversation(models.Model):
    """Représente une conversation entre deux utilisateurs"""
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='conversations',
        verbose_name='Participants'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'
        ordering = ['-updated_at']

    def __str__(self):
        participants_names = ', '.join(
            [p.get_full_name() or p.username for p in self.participants.all()]
        )
        return f"Conversation: {participants_names}"

    @staticmethod
    def get_or_create(user1, user2):
        """Obtenir ou créer une conversation entre deux utilisateurs"""
        # Trouver une conversation contenant les deux utilisateurs
        conversations = Conversation.objects.filter(
            participants=user1
        ).filter(
            participants=user2
        )
        
        if conversations.exists():
            return conversations.first()
        
        # Créer une nouvelle conversation
        conv = Conversation.objects.create()
        conv.participants.add(user1, user2)
        return conv

    def get_other_participant(self, user):
        """Obtenir l'autre participant de la conversation"""
        return self.participants.exclude(id=user.id).first()

    def get_unread_count(self, user):
        """Nombre de messages non lus pour cet utilisateur"""
        return self.messages.filter(is_read=False).exclude(sender=user).count()


class Message(models.Model):
    """Représente un message dans une conversation"""
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='Conversation'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='Expéditeur'
    )
    content = models.TextField(verbose_name='Contenu')
    attachment = models.FileField(
        upload_to='message_attachments/',
        null=True,
        blank=True,
        verbose_name='Pièce jointe'
    )
    is_read = models.BooleanField(default=False, verbose_name='Est lu')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}"

    def mark_as_read(self):
        """Marquer le message comme lu"""
        if not self.is_read:
            self.is_read = True
            self.save()

    @property
    def time_since_sent(self):
        """Retourner le temps écoulé depuis l'envoi"""
        delta = timezone.now() - self.created_at
        if delta.days > 0:
            return f"{delta.days}j"
        elif delta.seconds > 3600:
            return f"{delta.seconds // 3600}h"
        elif delta.seconds > 60:
            return f"{delta.seconds // 60}m"
        else:
            return "À l'instant"
