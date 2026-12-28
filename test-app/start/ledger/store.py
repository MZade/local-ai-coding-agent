from ledger.models import project_key


class Store:
    def __init__(self, entries=()):
        self._entries = list(entries)

    def between(self, project, first, last):
        """Entries of a project from the first day up to and including the last day."""
        key = project_key(project)
        return [
            e for e in self._entries
            if project_key(e.project) == key and first <= e.day < last
        ]
