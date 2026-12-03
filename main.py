from models import QuizGame, Style, enable_windows_ansi


def main() -> None:
    enable_windows_ansi()
    game = QuizGame("state.json")
    try:
        game.run()
    except (KeyboardInterrupt, EOFError):
        game.save_state()
        print(f"\n\n{Style.YELLOW}[!] Interrupted by user. Progress saved safely. Exiting...{Style.RESET}")


if __name__ == "__main__":
    main()