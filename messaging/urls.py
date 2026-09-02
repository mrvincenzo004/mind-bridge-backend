from django.urls import path

from .views import (
    MessageUserListView,
    UserConversationMessageView
)

urlpatterns = [

    path(
        "userlist/",
        MessageUserListView.as_view(),
        name="message-user-list",
    ),

    path(
        "messages/<uuid:user_id>/",
        UserConversationMessageView.as_view(),
        name="user-messages",
    ),
]