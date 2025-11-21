import re
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from django.core.exceptions import PermissionDenied
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from langchain_core.messages import HumanMessage, AIMessageChunk
from .workflow.graph import workflow, SYSTEM_PROMPT, tool_mapper
import uuid
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from .workflow.tools import (
    fetch_lstm_forecast,
    fetch_technicals,
    fetch_fundamentals,
)
from .workflow.graph import tavily_search
import json


# ------------------------------------------------------
# Conversation Management (list, create, rename, delete)
# ------------------------------------------------------
class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user).order_by(
            "-updated_at"
        )

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user,
            # thread_id=str(uuid.uuid4()),
        )

    @action(detail=True, methods=["post"])
    def rename(self, request, pk=None):
        """Rename a conversation (like Streamlit rename chat)"""
        convo = self.get_object()
        new_title = request.data.get("title", "").strip()
        if not new_title:
            return Response({"error": "New title required"}, status=400)
        convo.title = new_title
        convo.save()
        return Response(ConversationSerializer(convo).data)

    @action(detail=True, methods=["delete"])
    def clear(self, request, pk=None):
        """Clear messages of a conversation without deleting it"""
        convo = self.get_object()
        convo.messages.all().delete()
        convo.context_state = {}
        convo.save()
        return Response({"message": "Conversation cleared."}, status=204)

# hii tell me about tata consultancy
# ---------------------------------------
# Message Management (list, create, send)
# ---------------------------------------
class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Message.objects.filter(conversation__user=self.request.user).order_by("timestamp")

    def perform_create(self, serializer):
        conversation = serializer.validated_data["conversation"]
        if conversation.user != self.request.user:
            raise PermissionDenied("You cannot post to this conversation.")
        serializer.save()

    @action(detail=False, methods=["get"])
    def by_conversation(self, request):
        """
        Return all messages for a specific conversation.
        Expected query parameter: conversation_id
        """
        conversation_id = request.query_params.get("conversation_id")
        if not conversation_id:
            return Response({"error": "conversation_id query parameter is required"}, status=400)

        messages = Message.objects.filter(
            conversation__id=conversation_id,
            conversation__user=request.user,
        ).order_by("timestamp")

        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)

# ---------------------------------------
# Chat API (send message & get AI reply)
# ---------------------------------------
from rest_framework.views import APIView
from rest_framework import permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Conversation, Message
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
import uuid


class ChatAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        convo_id = request.data.get("conversation_id")
        user_text = request.data.get("text", "").strip()

        if not user_text:
            return Response({"error": "Message text required"}, status=status.HTTP_400_BAD_REQUEST)

        # --- Get or create conversation ---
        if convo_id:
            convo = get_object_or_404(Conversation, id=convo_id, user=request.user)
            is_new_convo = False
        else:
            convo = Conversation.objects.create(
                user=request.user,
                title="New Chat",
                thread_id=str(uuid.uuid4()),
            )
            is_new_convo = True

        thread_id = convo.thread_id

        # --- Keep track of new messages for this request ---
        new_messages = []

        # --- Save user message FIRST ---
        user_msg = Message.objects.create(
            conversation=convo,
            sender="user",
            text=user_text,
            metadata={"role": "user"}
        )
        new_messages.append(user_msg)

        # --- Prepare messages for workflow ---
        messages = [HumanMessage(content=user_text)]
        if is_new_convo:
            messages.insert(0, SystemMessage(content=SYSTEM_PROMPT))

        # --- Buffers for assembling full messages ---
        agent_buffer = []
        saved_tool_results = []

        for chunk, metadata in workflow.stream(
            {"messages": messages},
            config={"configurable": {"thread_id": thread_id}},
            stream_mode="messages",
        ):
            node = metadata.get("langgraph_node", "unknown")

            # Skip user messages (already saved)
            if isinstance(chunk, HumanMessage):
                continue

            # --- TOOL CALL detection ---
            if isinstance(chunk, AIMessageChunk) and chunk.additional_kwargs.get("tool_calls"):
                # Flush any pending agent text before switching to tool call
                if agent_buffer:
                    msg = Message.objects.create(
                        conversation=convo,
                        sender="agent",
                        text="".join(agent_buffer).strip(),
                        metadata={"role": "agent"},
                    )
                    new_messages.append(msg)
                    agent_buffer.clear()

                # Record each tool call (once)
                for call in chunk.additional_kwargs["tool_calls"]:
                    func = call.get("function", {})
                    tool_name = func.get("name", "unknown_tool")
                    tool_name = tool_mapper.get(tool_name, tool_name)
                    args_str = func.get("arguments", "{}")

                    try:
                        tool_args = json.loads(args_str)
                    except Exception:
                        tool_args = {"raw_args": args_str}

                    msg = Message.objects.create(
                        conversation=convo,
                        sender="tool_call",
                        text=f"Tool call initiated: {tool_name}",
                        metadata={
                            "role": "assistant",
                            "tool_name": tool_name,
                            "tool_args": tool_args,
                            "tool_call_id": call.get("id"),
                            "raw_tool_call": call,
                        },
                    )
                    new_messages.append(msg)

            # --- AGENT normal text chunks ---
            elif node == "assistant":
                if chunk.content:
                    agent_buffer.append(chunk.content)

            # --- TOOL RESULTS ---
            elif node == "tools":
                # Flush agent buffer first (so order remains natural)
                if agent_buffer:
                    msg = Message.objects.create(
                        conversation=convo,
                        sender="agent",
                        text="".join(agent_buffer).strip(),
                        metadata={"role": "agent"},
                    )
                    new_messages.append(msg)
                    agent_buffer.clear()

                tool_name = chunk.name or "unknown_tool"
                tool_name = tool_mapper.get(tool_name, tool_name)
                tool_args = getattr(chunk, 'additional_kwargs', {}).get('args', {})
                tool_text = str(chunk.content)

                msg = Message.objects.create(
                    conversation=convo,
                    sender="tool",
                    text=tool_text,
                    metadata={
                        "role": "tool",
                        "tool_name": tool_name,
                        "tool_args": tool_args,
                        "raw_output": chunk.content,
                    },
                )
                new_messages.append(msg)
                saved_tool_results.append(tool_name)

        # --- After loop ends, flush remaining agent text ---
        if agent_buffer:
            msg = Message.objects.create(
                conversation=convo,
                sender="agent",
                text="".join(agent_buffer).strip(),
                metadata={"role": "agent"},
            )
            new_messages.append(msg)

        # --- Update convo timestamp ---
        convo.updated_at = timezone.now()
        convo.save()

        # --- Serialize messages created in this request ---
        serialized_messages = [
            {
                "id": str(m.id),
                "sender": m.sender,
                "text": m.text,
                "metadata": m.metadata,
                "created_at": m.timestamp,
            }
            for m in new_messages
        ]

        return Response(
            {
                "conversation_id": str(convo.id),
                "thread_id": thread_id,
                "messages": serialized_messages,
                "tools_used": saved_tool_results,
            },
            status=status.HTTP_201_CREATED,
        )



@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def run_tool(request):
    """
    Debug endpoint: Run any tool directly.
    POST /api/run-tool/
    {
        "name": "lstm",
        "args": {
            "company_name": "TCS",
            "k": 3
        }
    }
    """
    name = request.data.get("name")
    args = request.data.get("args", {})

    # Map tool name → function
    tool_map = {
        "lstm": fetch_lstm_forecast,
        "technicals": fetch_technicals,
        "fundamentals": fetch_fundamentals,
        "web_search": tavily_search,
    }

    tool = tool_map.get(name)
    if not tool:
        return Response(
            {"error": "Invalid tool name. Use: lstm, technicals, fundamentals"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        # Call tool with args
        if name == "web_search":
            query = args.get("query", "")
            result = tool.invoke(query)
        else:
            result = tool.invoke(args)
        return Response(result, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
