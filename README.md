# Groq 8b LangGraph Agent

هذا المشروع عبارة عن وكيل (Agent) مبني باستخدام **LangGraph** ويعمل بواسطة نموذج **Groq Llama 3 8b**.

## المتطلبات
- مفتاح API لـ Groq (يجب وضعه في GitHub Secrets باسم `GROQ_API_KEY`).
- مفتاح API لـ Tavily للبحث (اختياري، يوضع باسم `TAVILY_API_KEY`).

## التثبيت
```bash
pip install -r requirements.txt
```

## التشغيل
يعتمد الوكيل على الرسم البياني المعرف في `agent.py`.
