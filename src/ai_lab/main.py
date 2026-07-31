"""Application entry point."""

from ai_lab.core.application.application import Application


def main() -> None:
    """Start the AI-Lab application."""
    app = Application()
    app.initialize()
    app.start()

    print(f"Application state: {app.state.name}")


if __name__ == "__main__":
    main()
