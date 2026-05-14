"""Small decorator used to record service actions."""

from functools import wraps


def audit_action(action_name):
    """Append a service action to the in-memory event log after success."""

    def decorator(function):
        @wraps(function)
        def wrapper(self, *args, **kwargs):
            result = function(self, *args, **kwargs)
            if hasattr(self, "_event_log"):
                self._event_log.append(action_name)
            return result

        return wrapper

    return decorator

