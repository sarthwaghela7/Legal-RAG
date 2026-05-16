from bot import chat

while True:
    q = input("\nYou: ")
    if q.lower() == "exit":
        break

    print("\nBot:", chat(q))