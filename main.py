
import asyncio

from agents.primary_agent import ask_hr_agent


async def main():
    print("=" * 50)
    print("ENTERPRISE HR AI ASSISTANT")
    print("=" * 50)

    question = input("\nAsk your HR assistant: ")

    print("\nThinking...\n")

    response = await ask_hr_agent(question)

    print("\nHR ASSISTANT:")
    print(response)


if __name__ == "__main__":
    asyncio.run(main())
