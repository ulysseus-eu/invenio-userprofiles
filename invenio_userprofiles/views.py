# SPDX-FileCopyrightText: 2015-2018 CERN.
# SPDX-FileCopyrightText: 2022 Northwestern University.
# SPDX-FileCopyrightText: 2023-2024 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Invenio module that adds userprofiles to the platform."""

from warnings import warn

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from flask_security.confirmable import send_confirmation_instructions
from invenio_base.utils import obj_or_import_string
from invenio_db import db
from invenio_i18n import lazy_gettext as _

from .forms import EmailProfileForm, PreferencesForm, ProfileForm, VerificationForm
from .models import UserProfileProxy
from .signals import preferences_updated, profile_updated


def create_blueprint(app):
    """Create blueprint."""
    blueprint = Blueprint(
        "invenio_userprofiles",
        __name__,
        template_folder="templates",
        url_prefix="/account/settings",
    )

    @blueprint.app_template_filter()
    def userprofile(value):
        """Retrieve user profile for a given user id."""
        warn("userprofile template filter is deprecated.", DeprecationWarning)
        return UserProfileProxy.get_by_userid(int(value))

    blueprint.add_url_rule("/profile", view_func=profile, methods=["GET", "POST"])
    if app.config.get("USERPROFILES_PREFERENCES_SEPARATE_PAGE", False):
        blueprint.add_url_rule(
            "/preferences", view_func=preferences, methods=["GET", "POST"]
        )

    return blueprint


@login_required
def profile():
    """View for editing a profile."""
    # Create forms
    verification_form = VerificationForm(formdata=None, prefix="verification")
    profile_form = profile_form_factory()
    separate_preferences = current_app.config.get(
        "USERPROFILES_PREFERENCES_SEPARATE_PAGE", False
    )
    preferences_form = None if separate_preferences else preferences_form_factory()

    # Pick form
    is_read_only = current_app.config.get("USERPROFILES_READ_ONLY", False)
    form_name = request.form.get("submit", None)
    if form_name == "profile" and not is_read_only:
        handle_form = handle_profile_form
        form = profile_form
    elif form_name == "verification":
        handle_form = handle_verification_form
        form = verification_form
    elif form_name == "preferences" and preferences_form:
        handle_form = handle_preferences_form
        form = preferences_form
    else:
        form = None

    # Process form
    if form:
        form.process(formdata=request.form)
        if form.validate_on_submit():
            handle_form(form)
            return redirect(url_for(".profile"), code=303)  # this endpoint

    return render_template(
        current_app.config["USERPROFILES_PROFILE_TEMPLATE"],
        verification_form=verification_form,
        profile_form=profile_form,
        preferences_form=preferences_form,
    )


@login_required
def preferences():
    """View for editing preferences, when they have their own page."""
    preferences_form = preferences_form_factory()

    if request.form.get("submit", None) == "preferences":
        preferences_form.process(formdata=request.form)
        if preferences_form.validate_on_submit():
            handle_preferences_form(preferences_form)
            return redirect(url_for(".preferences"), code=303)  # this endpoint

    return render_template(
        current_app.config["USERPROFILES_PREFERENCES_TEMPLATE"],
        preferences_form=preferences_form,
    )


def _form_class(config_key, default):
    """Get a form class from the config, or the default one."""
    return obj_or_import_string(current_app.config.get(config_key), default=default)


def profile_form_factory():
    """Create a profile form."""
    if current_app.config["USERPROFILES_EMAIL_ENABLED"]:
        form_cls = _form_class("USERPROFILES_EMAIL_PROFILE_FORM", EmailProfileForm)
    else:
        form_cls = _form_class("USERPROFILES_PROFILE_FORM", ProfileForm)
    return form_cls(formdata=None, obj=current_user, prefix="profile")


def preferences_form_factory():
    """Create a preferences form."""
    form_cls = _form_class("USERPROFILES_PREFERENCES_FORM", PreferencesForm)
    return form_cls(formdata=None, obj=current_user, prefix="preferences")


def handle_verification_form(form):
    """Handle email sending verification form."""
    send_confirmation_instructions(current_user)
    # NOTE: Flash message.
    flash(_("Verification email sent."), category="success")


def handle_profile_form(form):
    """Handle profile update form."""
    email_changed = False
    datastore = current_app.extensions["security"].datastore
    with db.session.begin_nested():
        if (
            current_app.config["USERPROFILES_EMAIL_ENABLED"]
            and form.email.data.lower() != current_user.email.lower()
        ):
            email_changed = True
        form.populate_obj(current_user)
        db.session.add(current_user)
        datastore.mark_changed(id(db.session), uid=current_user.id)
    datastore.commit()
    profile_updated.send(current_app._get_current_object(), user=current_user._get_current_object())

    if email_changed:
        send_confirmation_instructions(current_user)
        # NOTE: Flash message after successful update of profile.
        flash(
            _(
                "Profile was updated. We have sent a verification "
                "email to %(email)s. Please check it.",
                email=current_user.email.lower(),
            ),
            category="success",
        )
    else:
        # NOTE: Flash message after successful update of profile.
        flash(_("Profile was updated."), category="success")


def handle_preferences_form(form):
    """Handle preferences form."""
    form.populate_obj(current_user)
    db.session.add(current_user)
    current_app.extensions["security"].datastore.commit()
    preferences_updated.send(current_app._get_current_object(), user=current_user._get_current_object())
    # NOTE: Flash message after successful update of profile.
    flash(_("Preferences were updated."), category="success")
