import os
from openai import OpenAI
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

try:
    import streamlit as st
    openai_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", "")
    tavily_key = os.getenv("TAVILY_API_KEY") or st.secrets.get("TAVILY_API_KEY", "")
except:
    openai_key = os.getenv("OPENAI_API_KEY")
    tavily_key = os.getenv("TAVILY_API_KEY")

client = OpenAI(api_key=openai_key)
tavily = TavilyClient(api_key=tavily_key)

def generate_sub_questions(topic):
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are a research planning assistant. Break down a research topic into 4 specific sub-questions that together would give a comprehensive understanding of the topic. Return only the 4 questions as a numbered list, nothing else."
            },
            {
                "role": "user",
                "content": f"Break this topic into 4 research sub-questions: {topic}"
            }
        ],
        temperature=0.3
    )
    raw = response.choices[0].message.content
    questions = []
    for line in raw.split("\n"):
        line = line.strip()
        if line and line[0].isdigit():
            question = line.split(".", 1)[-1].strip()
            if question:
                questions.append(question)
    return questions[:4]

def search_web(query):
    try:
        results = tavily.search(query=query, max_results=3)
        sources = []
        for r in results.get("results", []):
            sources.append({
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", "")
            })
        return sources
    except Exception as e:
        return []

def summarize_sources(question, sources):
    if not sources:
        return "No relevant sources found for this question."
    
    sources_text = ""
    for i, s in enumerate(sources, 1):
        sources_text += f"\nSource {i}: {s['title']}\n{s['content']}\n"
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are a research analyst. Summarize the provided sources to answer the specific question. Be concise but thorough. Include key facts and insights."
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nSources:{sources_text}\n\nProvide a clear, informative answer based on these sources."
            }
        ],
        temperature=0.3,
        max_tokens=500
    )
    return response.choices[0].message.content

def synthesize_report(topic, questions, summaries):
    qa_text = ""
    for q, s in zip(questions, summaries):
        qa_text += f"\nQuestion: {q}\nAnswer: {s}\n"
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are an expert research writer. Write a comprehensive, well-structured research report based on the provided research findings. Use clear headings, include key insights, and end with a conclusion. Make it professional and thorough."
            },
            {
                "role": "user",
                "content": f"Write a comprehensive research report on: {topic}\n\nResearch Findings:{qa_text}"
            }
        ],
        temperature=0.4,
        max_tokens=2000
    )
    return response.choices[0].message.content

def answer_followup(question, report, chat_history):
    messages = [
        {
            "role": "system",
            "content": f"You are a helpful research assistant. Answer questions based on the following research report:\n\n{report}\n\nIf the question goes beyond the report, you can use your general knowledge but mention it."
        }
    ]
    for msg in chat_history:
        messages.append(msg)
    messages.append({"role": "user", "content": question})
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        max_tokens=800
    )
    return response.choices[0].message.content

def run_research_agent(topic, progress_callback=None):
    results = {
        "topic": topic,
        "sub_questions": [],
        "sources": [],
        "summaries": [],
        "report": ""
    }
    
    if progress_callback:
        progress_callback("🧠 Breaking topic into research questions...", 10)
    
    questions = generate_sub_questions(topic)
    results["sub_questions"] = questions
    
    all_sources = []
    all_summaries = []
    
    for i, question in enumerate(questions):
        if progress_callback:
            progress_callback(f"🔍 Researching: {question[:60]}...", 20 + (i * 15))
        
        sources = search_web(question)
        all_sources.append(sources)
        
        if progress_callback:
            progress_callback(f"📝 Summarizing findings for question {i+1}...", 25 + (i * 15))
        
        summary = summarize_sources(question, sources)
        all_summaries.append(summary)
    
    results["sources"] = all_sources
    results["summaries"] = all_summaries
    
    if progress_callback:
        progress_callback("✍️ Writing final research report...", 90)
    
    report = synthesize_report(topic, questions, all_summaries)
    results["report"] = report
    
    if progress_callback:
        progress_callback("✅ Research complete!", 100)
    
    return results