
from brain import get_response

print("================================")
print("      AI COMPANION")
print("================================")
print("Companion: Heyyy! Enna pandra? 😁")
print("Type 'exit' to stop.\n")

while True:
    user_message = input("You: ")

    if user_message.lower() == "exit":
        print("Companion: Seri, aptiyee poyidu! 😂")
        break

    reply = get_response(user_message)

    print("Companion:", reply)
