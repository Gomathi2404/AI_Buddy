import queue
import random
import threading

from brain import get_response, get_unprompted

# Genman talks on his own if you stay silent for this many seconds (random in between).
UNPROMPTED_ENABLED = True  # set to False if you do not want him to speak first
IDLE_MIN_SECONDS = 180
IDLE_MAX_SECONDS = 360
# He never sends more than this many messages in a row without a reply from you.
MAX_UNPROMPTED_IN_A_ROW = 1

print("================================")
print("      AI COMPANION")
print("================================")
print("Type 'exit' to stop.\n")

typed = queue.Queue()
ready = threading.Event()
ready.set()


def reader():
    while True:
        ready.wait()
        ready.clear()
        try:
            line = input("You: ")
        except EOFError:
            line = "exit"
        typed.put(line)
        if line.strip().lower() == "exit":
            break


def show(reply, action):
    print("Genman:", reply)
    # Later this will trigger the real animation. For now it is just shown.
    if action:
        print(f"   [Genman starts to {action}]")


threading.Thread(target=reader, daemon=True).start()
unprompted = 0

while True:
    try:
        line = typed.get(timeout=random.uniform(IDLE_MIN_SECONDS, IDLE_MAX_SECONDS))
    except queue.Empty:
        if UNPROMPTED_ENABLED and unprompted < MAX_UNPROMPTED_IN_A_ROW:
            reply, action = get_unprompted()
            if reply:
                print()
                show(reply, action)
                print("You: ", end="", flush=True)
                unprompted += 1
        continue

    unprompted = 0

    if line.strip().lower() == "exit":
        print("Genman: Seri, poi vaa.")
        break

    if line.strip():
        reply, action = get_response(line)
        show(reply, action)

    ready.set()