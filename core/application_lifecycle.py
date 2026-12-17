"""Background process lifecycle for Desktop Translator."""

from threading import Event
from typing import Optional


class ApplicationLifecycle:
    """Track whether the application and its translator are active."""

    def __init__(self) -> None:
        self._shutdown = Event()
        self._running = False
        self._active = False

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def is_active(self) -> bool:
        return self._active

    def start(self) -> None:
        """Start the background application with translation enabled."""
        if self._running:
            return
        self._shutdown.clear()
        self._running = True
        self.activate()

    def activate(self) -> None:
        """Enable translator work without restarting the application."""
        if not self._running:
            raise RuntimeError("The application must be started before activation.")
        self._active = True

    def deactivate(self) -> None:
        """Disable translator work while keeping the application running."""
        if self._running:
            self._active = False

    def stop(self) -> None:
        """Stop the application and wake any thread waiting for shutdown."""
        self._active = False
        self._running = False
        self._shutdown.set()

    def wait_for_shutdown(self, timeout: Optional[float] = None) -> bool:
        """Wait for :meth:`stop`; return whether shutdown was requested."""
        return self._shutdown.wait(timeout)

    def run(self) -> None:
        """Run until shutdown is requested or the process receives Ctrl+C."""
        self.start()
        try:
            self.wait_for_shutdown()
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()
