from langchain_ollama import ChatOllama

print("Creating LLM...")

llm = ChatOllama(
    model="qwen3.5:4b",
    temperature=0.2
)

print("Calling LLM...")

response = llm.invoke("Say hello in one sentence.")

print("Response received:")
print(response.content)

print("TEST FINISHED")