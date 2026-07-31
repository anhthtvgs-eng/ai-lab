class Application:
    """Main AI-Lab application."""

    def __init__(self) -> None:
        self.name = "AI-Lab"

    def start(self) -> None:
        print(f"{self.name} is starting...")

    def stop(self) -> None:
        print(f"{self.name} is stopping...")
