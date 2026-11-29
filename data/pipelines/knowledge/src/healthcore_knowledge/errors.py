"""Content-free errors; never attach source text, questions or credentials."""


class KnowledgeError(Exception):
    """Controlled pipeline failure."""


class CorpusError(KnowledgeError):
    """The allowlisted educational corpus is unavailable or unapproved."""


class ConfigurationError(KnowledgeError):
    """Required explicit configuration is missing or inconsistent."""


class IndexNotReady(KnowledgeError):
    """No complete compatible educational index is available."""


class ProviderUnavailable(KnowledgeError):
    """A provider failed without exposing its response or request."""


class InputRejected(KnowledgeError):
    """Non-policy, sensitive or unsafe input is outside educational scope."""
