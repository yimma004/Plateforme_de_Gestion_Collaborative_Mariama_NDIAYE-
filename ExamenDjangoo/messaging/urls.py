from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('conversation/<int:conv_id>/', views.conversation_detail, name='conversation'),
    path('start/<int:user_id>/', views.start_conversation, name='start'),
    path('search/', views.search_users, name='search_users'),
]
