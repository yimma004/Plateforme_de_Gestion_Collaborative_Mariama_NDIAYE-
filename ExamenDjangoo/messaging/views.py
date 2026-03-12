from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Conversation, Message
from accounts.models import CustomUser


@login_required
def inbox(request):
    """Liste des conversations de l'utilisateur"""
    conversations = Conversation.objects.filter(
        participants=request.user
    ).prefetch_related('participants', 'messages')
    
    # Calculer les non-lus pour chaque conversation
    conversations_with_unread = []
    for conv in conversations:
        unread_count = conv.get_unread_count(request.user)
        other_participant = conv.get_other_participant(request.user)
        last_message = conv.messages.last()
        conversations_with_unread.append({
            'conversation': conv,
            'unread_count': unread_count,
            'other_participant': other_participant,
            'last_message': last_message,
        })
    
    context = {
        'conversations': conversations_with_unread,
        'total_unread': sum(c['unread_count'] for c in conversations_with_unread),
    }
    return render(request, 'messaging/inbox.html', context)


@login_required
def conversation_detail(request, conv_id):
    """Détail d'une conversation"""
    conversation = get_object_or_404(Conversation, id=conv_id)
    
    # Vérifier que l'utilisateur participe à la conversation
    if request.user not in conversation.participants.all():
        messages.error(request, "Accès refusé à cette conversation.")
        return redirect('messaging:inbox')
    
    # Marquer les messages comme lus
    unread_messages = conversation.messages.filter(
        is_read=False
    ).exclude(sender=request.user)
    for msg in unread_messages:
        msg.mark_as_read()
    
    # Envoyer un message
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        attachment = request.FILES.get('attachment')
        
        if content or attachment:
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                content=content,
                attachment=attachment,
            )
            messages.success(request, 'Message envoyé!')
            return redirect('messaging:conversation', conv_id=conv_id)
    
    other_participant = conversation.get_other_participant(request.user)
    all_messages = conversation.messages.all()
    
    context = {
        'conversation': conversation,
        'messages': all_messages,
        'other_participant': other_participant,
    }
    return render(request, 'messaging/conversation.html', context)


@login_required
def start_conversation(request, user_id):
    """Démarrer une conversation ou rediriger vers existante"""
    other_user = get_object_or_404(CustomUser, id=user_id)
    
    if other_user == request.user:
        messages.error(request, "Vous ne pouvez pas discuter avec vous-même!")
        return redirect('messaging:inbox')

    conversation = Conversation.get_or_create(request.user, other_user)
    return redirect('messaging:conversation', conv_id=conversation.id)
@login_required
def search_users(request):
    """API pour chercher des utilisateurs pour démarrer une conversation"""
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return render(request, 'messaging/search_users.html', {
            'users': [],
            'query': query,
        })
    
    users = CustomUser.objects.filter(
        Q(username__icontains=query) |
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query)
    ).exclude(id=request.user.id)[:10]
    
    context = {
        'users': users,
        'query': query,
    }
    return render(request, 'messaging/search_users.html', context)
