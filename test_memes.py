from meme_search import search_memes

print("Meme search test. Type 'exit' to stop.\n")

while True:
    message = input("You: ")

    if message.lower() == "exit":
        break

    results = search_memes(message)

    if not results:
        print("  no meme matched\n")
        continue

    for meme in results:
        print(f"  match: {meme['name']} ({meme['category']})")
        print(f"  meaning: {meme['meaning']}")

    print()