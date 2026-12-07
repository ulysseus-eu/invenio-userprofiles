# SPDX-FileCopyrightText: 2016-2018 CERN.
# SPDX-License-Identifier: MIT

"""Default configuration."""

USERPROFILES = True
"""Enable or disable module extensions."""

USERPROFILES_EMAIL_ENABLED = True
"""Include the user email in the profile form."""

USERPROFILES_EXTEND_SECURITY_FORMS = False
"""Extend the Invenio-Accounts user registration forms."""

USERPROFILES_PROFILE_TEMPLATE = "invenio_userprofiles/settings/profile.html"
"""Default profile template."""

USERPROFILES_PROFILE_URL = "/account/settings/profile/"
"""Default profile URL endpoint."""

USERPROFILES_PREFERENCES_SEPARATE_PAGE = False
"""Show the preferences form on its own settings page instead of the profile page."""

USERPROFILES_PREFERENCES_TEMPLATE = "invenio_userprofiles/settings/preferences.html"
"""Preferences template, used when ``USERPROFILES_PREFERENCES_SEPARATE_PAGE`` is set."""

USERPROFILES_BASE_TEMPLATE = None
"""Base templates for user profile module."""

USERPROFILES_SETTINGS_TEMPLATE = None
"""Settings base templates for user profile module."""

USERPROFILES_READ_ONLY = False
"""Make the user profiles read-only."""

USERPROFILES_PROFILE_FORM = None
"""Profile form class, or its import path.

Defaults to :class:`invenio_userprofiles.forms.ProfileForm`. A subclass can add
fields; give it a ``profile_proxy_cls`` that maps them to the user profile.
"""

USERPROFILES_EMAIL_PROFILE_FORM = None
"""Profile form class used when ``USERPROFILES_EMAIL_ENABLED`` is set.

Defaults to :class:`invenio_userprofiles.forms.EmailProfileForm`.
"""

USERPROFILES_PREFERENCES_FORM = None
"""Preferences form class, or its import path.

Defaults to :class:`invenio_userprofiles.forms.PreferencesForm`.
"""
