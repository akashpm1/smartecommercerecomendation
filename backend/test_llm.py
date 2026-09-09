from ai.llm import llm


response = llm.invoke(
    "Explain e-commerce recommendation systems in two sentences."
)

print(response.content)