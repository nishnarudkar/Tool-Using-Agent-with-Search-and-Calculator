from agent.agent import ToolAgent

agent = ToolAgent()

while True:
    question = input("\nAsk a question (type exit to quit): ")

    if question.lower() == "exit":
        break

    answer = agent.ask(question)
    print("\nFinal Answer:")
    print(answer)