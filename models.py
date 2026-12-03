from __future__ import annotations

import json
import os
from pathlib import Path


class Style:
    """ANSI color codes for clean terminal UI (standard library only)."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE = "\033[94m"


def enable_windows_ansi() -> None:
    """Enable ANSI escape sequences on Windows terminals."""
    if os.name == "nt":
        os.system("")


def read_int_in_range(prompt: str, min_val: int, max_val: int) -> int:
    """Read and validate an integer within [min_val, max_val]."""
    while True:
        raw = input(prompt).strip()
        if not raw:
            print(f"{Style.YELLOW}[!] Input cannot be empty. Please enter a number ({min_val}-{max_val}).{Style.RESET}")
            continue
        try:
            value = int(raw)
        except ValueError:
            print(f"{Style.RED}[!] '{raw}' is not a valid number. Enter {min_val}-{max_val}.{Style.RESET}")
            continue
        if value < min_val or value > max_val:
            print(f"{Style.RED}[!] Out of range. Please choose between {min_val} and {max_val}.{Style.RESET}")
            continue
        return value


def read_non_empty_text(prompt: str) -> str:
    """Read non-empty text input."""
    while True:
        raw = input(prompt).strip()
        if not raw:
            print(f"{Style.YELLOW}[!] This field cannot be empty. Try again.{Style.RESET}")
            continue
        return raw


class Quiz:
    """Represents a single multiple-choice quiz item."""

    def __init__(self, question: str, choices: list[str], answer: int, fun_fact: str = "") -> None:
        self.question = question
        self.choices = choices
        self.answer = answer
        self.fun_fact = fun_fact

    def display(self, number: int | None = None, total: int | None = None) -> None:
        header = f"Question {number}/{total}" if number and total else "Question"
        print(f"\n{Style.CYAN}{Style.BOLD}┌─ {header} ───────────────────────────────────────────{Style.RESET}")
        print(f"{Style.BOLD}│ {self.question}{Style.RESET}")
        print(f"{Style.CYAN}├─────────────────────────────────────────────────────────{Style.RESET}")
        labels = ["A", "B", "C", "D"]
        for idx, choice in enumerate(self.choices, start=1):
            label = labels[idx - 1] if idx <= len(labels) else str(idx)
            print(f"{Style.CYAN}│{Style.RESET}  [{Style.YELLOW}{idx}{Style.RESET}] {label}. {choice}")
        print(f"{Style.CYAN}└─────────────────────────────────────────────────────────{Style.RESET}")

    def check_answer(self, user_answer: int) -> bool:
        return user_answer == self.answer

    def to_dict(self) -> dict:
        data = {
            "question": self.question,
            "choices": self.choices,
            "answer": self.answer,
        }
        if self.fun_fact:
            data["fun_fact"] = self.fun_fact
        return data

    @classmethod
    def from_dict(cls, data: dict) -> Quiz:
        if not isinstance(data, dict):
            raise ValueError("Quiz entry must be a JSON object.")
        question = str(data["question"]).strip()
        choices = [str(c).strip() for c in data["choices"]]
        answer = int(data["answer"])
        if not question or len(choices) != 4 or answer not in (1, 2, 3, 4):
            raise ValueError("Invalid quiz structure in state.json.")
        fun_fact = str(data.get("fun_fact", "")).strip()
        return cls(question=question, choices=choices, answer=answer, fun_fact=fun_fact)


def get_default_quizzes() -> list[Quiz]:
    """Return 7 default quizzes on Indonesian Culture & Food."""
    return [
        Quiz(
            "Which slow-cooked beef dish from West Sumatra was voted the world's most delicious food by CNN readers?",
            ["Pempek", "Rendang", "Gudeg", "Rawon"],
            2,
            "Rendang is slow-cooked for hours in coconut milk and spices until caramelized, preserving it naturally for weeks.",
        ),
        Quiz(
            "What traditional Indonesian textile art uses hot beeswax and a spouted copper tool called a 'canting'?",
            ["Songket", "Ulos", "Batik", "Tenun Ikat"],
            3,
            "UNESCO recognized Indonesian Batik as a Masterpiece of Oral and Intangible Heritage of Humanity in 2009.",
        ),
        Quiz(
            "Which traditional bamboo musical instrument from West Java produces a single note when shaken?",
            ["Sasando", "Kolintang", "Gamelan", "Angklung"],
            4,
            "Because each Angklung plays only one note, musicians must collaborate in sync to perform a full melody.",
        ),
        Quiz(
            "What is the staple dish from Maluku and Papua made from sago starch with a glue-like texture?",
            ["Papeda", "Tiwul", "Ketupat", "Lontong"],
            1,
            "Papeda is traditionally twirled onto wooden forks called 'gata-gata' and served with tangy yellow fish soup.",
        ),
        Quiz(
            "Which dark-broth beef soup from East Java gets its signature rich black color from 'kluwek' nuts?",
            ["Soto Betawi", "Coto Makassar", "Rawon", "Sop Konro"],
            3,
            "Raw kluwek seeds contain hydrogen cyanide and must be fermented and boiled properly to become safe and flavorful.",
        ),
        Quiz(
            "In Balinese culture, what is the traditional Kecak dance famously known for instead of musical instruments?",
            ["Bamboo flutes", "A chorus chanting 'cak'", "Bronze gongs", "Shadow puppets"],
            2,
            "Dozens of performers sit in concentric circles chanting 'cak-cak-cak' rhythmically to depict the Ramayana epic.",
        ),
        Quiz(
            "Which sweet jackfruit stew slow-cooked with palm sugar and coconut milk is the culinary icon of Yogyakarta?",
            ["Gudeg", "Opor Ayam", "Sayur Lodeh", "Karedok"],
            1,
            "Traditional Gudeg gets its reddish-brown color from teak leaves boiled together with young jackfruit for hours.",
        ),
    ]


class QuizGame:
    """Manages game state, persistence (state.json), and user interactions."""

    def __init__(self, state_file: str = "state.json") -> None:
        self.state_path = Path(state_file)
        self.quizzes: list[Quiz] = []
        self.best_score: int | None = None
        self.load_state()

    def load_state(self) -> None:
        """Load quizzes and best_score from state.json, recovering gracefully on errors."""
        if not self.state_path.exists():
            self.quizzes = get_default_quizzes()
            self.best_score = None
            self.save_state()
            return

        try:
            with self.state_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict) or "quizzes" not in data:
                raise ValueError("Missing required keys in state.json.")

            loaded_quizzes = [Quiz.from_dict(item) for item in data["quizzes"]]
            raw_best = data.get("best_score", None)
            if raw_best is not None and not isinstance(raw_best, int):
                raise ValueError("best_score must be an integer or null.")

            self.quizzes = loaded_quizzes
            self.best_score = raw_best
        except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError) as err:
            print(f"\n{Style.YELLOW}[!] Warning: '{self.state_path}' was corrupted or unreadable ({err}).{Style.RESET}")
            print(f"{Style.CYAN}[*] Restoring default Indonesian Culture & Food quizzes...{Style.RESET}")
            self.quizzes = get_default_quizzes()
            self.best_score = None
            self.save_state()

    def save_state(self) -> None:
        """Save quizzes and best_score to state.json using UTF-8 encoding."""
        payload = {
            "quizzes": [quiz.to_dict() for quiz in self.quizzes],
            "best_score": self.best_score,
        }
        try:
            with self.state_path.open("w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
        except OSError as err:
            print(f"{Style.RED}[!] Failed to save data to '{self.state_path}': {err}{Style.RESET}")

    def show_banner(self) -> None:
        print(f"\n{Style.CYAN}{Style.BOLD}========================================================={Style.RESET}")
        print(f"{Style.MAGENTA}{Style.BOLD}       NUSANTARA QUEST: INDONESIAN CULTURE & FOOD        {Style.RESET}")
        print(f"{Style.DIM}       Terminal Quiz Challenge | Quizzes Loaded: {len(self.quizzes)}       {Style.RESET}")
        print(f"{Style.CYAN}{Style.BOLD}========================================================={Style.RESET}")

    def show_menu(self) -> None:
        self.show_banner()
        print(f"  {Style.YELLOW}1.{Style.RESET} Play Quiz")
        print(f"  {Style.YELLOW}2.{Style.RESET} Add Quiz")
        print(f"  {Style.YELLOW}3.{Style.RESET} Quiz List")
        print(f"  {Style.YELLOW}4.{Style.RESET} Check Score")
        print(f"  {Style.YELLOW}5.{Style.RESET} Exit")
        print(f"{Style.CYAN}---------------------------------------------------------{Style.RESET}")

    def _get_rank_title(self, score: int, total: int) -> str:
        ratio = score / total if total else 0
        if ratio == 1.0:
            return "Nusantara Grandmaster"
        if ratio >= 0.7:
            return "Cultural Explorer"
        if ratio >= 0.4:
            return "Culinary Traveler"
        return "Nusantara Newcomer"

    def play_quiz(self) -> None:
        if not self.quizzes:
            print(f"\n{Style.YELLOW}[!] No quizzes available yet. Add a quiz first!{Style.RESET}")
            return

        total = len(self.quizzes)
        score = 0
        streak = 0

        print(f"\n{Style.GREEN}{Style.BOLD}>>> Starting Quiz! Answer {total} questions (enter 1-4).{Style.RESET}")

        for idx, quiz in enumerate(self.quizzes, start=1):
            quiz.display(number=idx, total=total)
            user_choice = read_int_in_range(f"{Style.BOLD}Your answer (1-4): {Style.RESET}", 1, 4)

            if quiz.check_answer(user_choice):
                score += 1
                streak += 1
                streak_msg = f" | Streak: {streak}x!" if streak >= 2 else ""
                print(f"{Style.GREEN}{Style.BOLD}[+] Correct!{Style.RESET}{Style.MAGENTA}{streak_msg}{Style.RESET}")
            else:
                streak = 0
                correct_text = quiz.choices[quiz.answer - 1]
                print(f"{Style.RED}{Style.BOLD}[-] Wrong!{Style.RESET} Correct answer: [{quiz.answer}] {correct_text}")

            if quiz.fun_fact:
                print(f"{Style.BLUE}    Fun Fact: {quiz.fun_fact}{Style.RESET}")

        percentage = (score / total) * 100
        rank = self._get_rank_title(score, total)

        print(f"\n{Style.CYAN}{Style.BOLD}==================== QUIZ SUMMARY ======================={Style.RESET}")
        print(f"  Correct Answers : {Style.BOLD}{score} / {total}{Style.RESET} ({percentage:.1f}%)")
        print(f"  Earned Title    : {Style.MAGENTA}{Style.BOLD}{rank}{Style.RESET}")

        if self.best_score is None or score > self.best_score:
            self.best_score = score
            self.save_state()
            print(f"  {Style.GREEN}{Style.BOLD}[NEW RECORD] Best score updated to {self.best_score}!{Style.RESET}")
        else:
            print(f"  Current Best    : {self.best_score}")
        print(f"{Style.CYAN}{Style.BOLD}========================================================={Style.RESET}")

    def add_quiz(self) -> None:
        print(f"\n{Style.CYAN}{Style.BOLD}--- Add a New Indonesian Culture & Food Quiz ---{Style.RESET}")
        question = read_non_empty_text("Enter question: ")
        choices: list[str] = []
        for i in range(1, 5):
            choice = read_non_empty_text(f"Enter choice {i}: ")
            choices.append(choice)
        answer = read_int_in_range("Enter correct choice number (1-4): ", 1, 4)
        fun_fact = input("Enter an optional fun fact (or press Enter to skip): ").strip()

        new_quiz = Quiz(question=question, choices=choices, answer=answer, fun_fact=fun_fact)
        self.quizzes.append(new_quiz)
        self.save_state()
        print(f"{Style.GREEN}[+] Quiz saved! Total quizzes now: {len(self.quizzes)}.{Style.RESET}")

    def show_quiz_list(self) -> None:
        print(f"\n{Style.CYAN}{Style.BOLD}--- Saved Quiz List ({len(self.quizzes)} total) ---{Style.RESET}")
        if not self.quizzes:
            print(f"{Style.YELLOW}[!] No quizzes found. Use 'Add Quiz' to create one.{Style.RESET}")
            return

        for idx, quiz in enumerate(self.quizzes, start=1):
            print(f"\n{Style.BOLD}{idx}. {quiz.question}{Style.RESET}")
            for c_idx, choice in enumerate(quiz.choices, start=1):
                marker = f" {Style.GREEN}<-- Correct{Style.RESET}" if c_idx == quiz.answer else ""
                print(f"   {c_idx}) {choice}{marker}")

    def check_score(self) -> None:
        print(f"\n{Style.CYAN}{Style.BOLD}--- Best Score Record ---{Style.RESET}")
        if self.best_score is None:
            print(f"{Style.YELLOW}[!] No quiz has been played yet. Play a round to set your record!{Style.RESET}")
        else:
            print(f"  Highest Score : {Style.GREEN}{Style.BOLD}{self.best_score}{Style.RESET} (out of {len(self.quizzes)} current quizzes)")

    def run(self) -> None:
        while True:
            self.show_menu()
            choice = read_int_in_range(f"{Style.BOLD}Choose an option (1-5): {Style.RESET}", 1, 5)
            if choice == 1:
                self.play_quiz()
            elif choice == 2:
                self.add_quiz()
            elif choice == 3:
                self.show_quiz_list()
            elif choice == 4:
                self.check_score()
            elif choice == 5:
                self.save_state()
                print(f"\n{Style.CYAN}Terima kasih! Progress saved to '{self.state_path}'. Goodbye!{Style.RESET}")
                break