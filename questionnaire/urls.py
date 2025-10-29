from django.urls import path
from . import views
from . import consumers

app_name = "questionnaire"
urlpatterns = [
    path("", views.index, name = "index"),
    path("participant/", views.participant, name = "participant"),
    path("options/", views.options, name = "options"),
    path("conversation_stream/<str:speaker>/", views.conversation_stream, name = "conversation_stream"),
    path("questionnaire/", views.questionnaire, name = "questionnaire"),
    path("ws/chat", consumers.ChatConsumer.as_asgi(), name="chat"),
    path("done/", views.done, name = "done"),
    path("appendix/", views.appendix, name = "appendix")
]
