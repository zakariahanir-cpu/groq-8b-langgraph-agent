import os
from collections.abc import Sequence
from typing import Annotated, Literal, TypedDict

# استيراد مفتاح API من متغيرات البيئة (GitHub Secrets)
# يتم تعيين GROQ_API_KEY في إعدادات المستودع على GitHub
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import BaseMessage
from langgraph.graph import END, StateGraph, add_messages
from langgraph.prebuilt import ToolNode

# إعداد الأدوات
tools = [TavilySearchResults(max_results=1)]

# إعداد نموذج Groq 8b (Llama 3)
model = ChatGroq(
    temperature=0, 
    model_name="llama3-8b-8192", 
    api_key=GROQ_API_KEY
)

# ربط الأدوات بالنموذج
model = model.bind_tools(tools)

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

# دالة تحديد الاستمرار أو التوقف
def should_continue(state):
    messages = state["messages"]
    last_message = messages[-1]
    # إذا لم تكن هناك طلبات للأدوات، ننتهي
    if not last_message.tool_calls:
        return "end"
    # بخلاف ذلك، نستمر
    else:
        return "continue"

# دالة استدعاء النموذج
def call_model(state):
    messages = state["messages"]
    response = model.invoke(messages)
    # نعيد قائمة لأنها ستضاف إلى القائمة الحالية
    return {"messages": [response]}

# تعريف عقدة الأدوات
tool_node = ToolNode(tools)

# تعريف الرسم البياني (Graph)
workflow = StateGraph(AgentState)

# إضافة العقد
workflow.add_node("agent", call_model)
workflow.add_node("action", tool_node)

# تحديد نقطة الدخول
workflow.set_entry_point("agent")

# إضافة الحواف الشرطية
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "action",
        "end": END,
    },
)

# إضافة حافة عادية من الأدوات إلى الوكيل
workflow.add_edge("action", "agent")

# تجميع الرسم البياني
graph = workflow.compile()
