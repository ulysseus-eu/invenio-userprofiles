# SPDX-FileCopyrightText: 2026 Ulysseus European University.
# SPDX-License-Identifier: MIT

"""Signals sent by the user profile settings pages."""

from blinker import Namespace

_signals = Namespace()

profile_updated = _signals.signal("profile-updated")
"""Sent after a user saved the profile form, once the change is committed.

Sender: the application. Keyword argument: ``user``, the updated user.
"""

preferences_updated = _signals.signal("preferences-updated")
"""Sent after a user saved the preferences form, once the change is committed.

Sender: the application. Keyword argument: ``user``, the updated user.
"""
