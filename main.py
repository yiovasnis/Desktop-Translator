"""Desktop Translator application entry point."""

from core.application_lifecycle import ApplicationLifecycle


def main() -> None:
    """Keep the application process alive until it is asked to stop."""
    ApplicationLifecycle().run()


if __name__ == "__main__":
    main()
