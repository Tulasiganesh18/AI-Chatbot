import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

# Load environment variables
load_dotenv()

# API Keys
groq_api_key = os.getenv("GROQ_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

# Clients
groq_client = Groq(api_key=groq_api_key)
tavily_client = TavilyClient(api_key=tavily_api_key)

# Page Config
st.set_page_config(
    page_title="AI Chatbot with Live Web Search",
    page_icon="🤖",
)

st.title("🤖 AI Chatbot")
st.caption("Powered by Groq + Tavily Search")

# Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
prompt = st.chat_input("Ask anything...")

if prompt:

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("Searching the web..."):

        # Search Internet
        search = tavily_client.search(
            query=prompt,
            search_depth="advanced",
            max_results=5
        )

        context = ""

        for result in search["results"]:
            context += f"""
Title: {result['title']}

Content:
{result['content']}

Source:
{result['url']}

-------------------------
"""

    system_prompt = f"""
You are a helpful AI assistant.

Use ONLY the information below to answer.

If information is insufficient, say so.

Information:

{context}
"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    answer = response.choices[0].message.content

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

    with st.chat_message("assistant"):
        st.markdown(answer)