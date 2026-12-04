from meme_search import search_memes

message = input("You: ")

results = search_memes(message)

print("\nFound memes:")

for meme in results:
    print(meme["name"])
    print(meme["meaning"])
    print("----------------")