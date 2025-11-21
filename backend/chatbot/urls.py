from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import ConversationViewSet, MessageViewSet, ChatAPIView, run_tool

router = DefaultRouter()
router.register("conversations", ConversationViewSet, basename="conversation")
router.register("messages", MessageViewSet, basename="message")

urlpatterns = [
    path("chat/", ChatAPIView.as_view(), name="chat"),
    # path("run-tool/", run_tool, name="run-tool"), 
    path("", include(router.urls)),
]
