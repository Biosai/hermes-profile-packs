"""The one sentence that tells an agent where a skill's current settings are.

Hermes adds a `[Skill config]` block when a skill is started as a command, preloaded or
run from cron, but not when the agent opens the skill itself. Without this sentence the
agent sees only the declared defaults and silently ignores a value the team has set.
Every skill that declares settings opens its `## Configuration` section with it.
"""

LOOKUP = ("Current values are in a `[Skill config]` block. For a key that is in none, run "
          "`hermes config get skills.config --json` (its \"not a recognized config key\" notice is harmless); "
          "if it is missing there too, its default applies. "
          "If you cannot run that, say that you are using the defaults.")


def says_where_values_are(section: str) -> bool:
    """True when a Configuration section opens with the sentence, however its lines wrap."""
    return " ".join(section.split()).startswith(LOOKUP)


def own_words(text: str) -> int:
    """Words of a skill, without the standard sentence: a word limit is about its own content."""
    return len(" ".join(text.split()).replace(LOOKUP, "").split())
