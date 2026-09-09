from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="llama3:latest",
    temperature=0.2
)