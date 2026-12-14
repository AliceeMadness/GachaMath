class GameError(Exception):
    """Error que se enseña al jugador, con su código HTTP."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status
