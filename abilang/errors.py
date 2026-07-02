"""
AbiLang FAH Error System.

All runtime and syntax errors in AbiLang raise FahError,
which is caught at the top level and displayed cleanly to the user.
"""


class FahError(Exception):
    """
    The FAH error — AbiLang's unified error type.

    Used for both lexer/parse errors (syntax) and interpreter errors (runtime).
    Always prefixes messages with 'FAH:' so the user knows it's an AbiLang error,
    not a raw Python traceback.
    """

    def __init__(self, message: str):
        # Ensure every error message starts with the FAH prefix.
        if not message.startswith("FAH:"):
            message = f"FAH: {message}"
        super().__init__(message)
