
def main():
    while True:
        _input = input("mini-git> ").strip()

        if _input == "":
            continue

        if _input.lower() == "exit" or _input.lower() == "quit":
            print(f"장비를 정지합니다.")
            return

        print(f"{_input}")
