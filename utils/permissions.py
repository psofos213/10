"""
Tiered permission system: Owner > Admin > Support.

- Owner: a single hardcoded Discord user ID (config.OWNER_ID). Full control,
  always passes every check.
- Admin: anyone with Discord's built-in Administrator permission in the guild.
- Support: anyone holding the configured SUPPORT_ROLE_ID. Can view orders /
  customer history but not destructive actions (delete packages, etc.)
  unless explicitly allowed.

Use as decorators on app_commands, or call the functions directly inside
button/modal callbacks (where app_commands.checks decorators don't apply).
"""
from __future__ import annotations

from functools import wraps
from typing import Callable

import discord
from discord import app_commands

from config.settings import settings


def is_owner(user: discord.abc.User) -> bool:
    return user.id == settings.owner_id


def is_admin(member: discord.Member) -> bool:
    if is_owner(member):
        return True
    return member.guild_permissions.administrator


def is_support(member: discord.Member) -> bool:
    if is_admin(member):
        return True
    if settings.support_role_id == 0:
        return False
    return any(role.id == settings.support_role_id for role in member.roles)


class PermissionError(app_commands.AppCommandError):
    """Raised when a user lacks the required permission tier."""

    def __init__(self, required_tier: str):
        self.required_tier = required_tier
        super().__init__(f"Missing required permission tier: {required_tier}")


def require_owner():
    async def predicate(interaction: discord.Interaction) -> bool:
        if not is_owner(interaction.user):
            raise PermissionError("Owner")
        return True

    return app_commands.check(predicate)


def require_admin():
    async def predicate(interaction: discord.Interaction) -> bool:
        if not isinstance(interaction.user, discord.Member) or not is_admin(interaction.user):
            raise PermissionError("Admin")
        return True

    return app_commands.check(predicate)


def require_support():
    async def predicate(interaction: discord.Interaction) -> bool:
        if not isinstance(interaction.user, discord.Member) or not is_support(interaction.user):
            raise PermissionError("Support")
        return True

    return app_commands.check(predicate)


async def check_admin_interaction(interaction: discord.Interaction) -> bool:
    """For use inside button/modal callbacks where decorators don't apply.

    Sends an ephemeral error message and returns False if the check fails.
    """
    if not isinstance(interaction.user, discord.Member) or not is_admin(interaction.user):
        await interaction.response.send_message(
            "❌ Δεν έχεις τα απαραίτητα δικαιώματα για αυτή την ενέργεια.", ephemeral=True
        )
        return False
    return True


async def check_support_interaction(interaction: discord.Interaction) -> bool:
    if not isinstance(interaction.user, discord.Member) or not is_support(interaction.user):
        await interaction.response.send_message(
            "❌ Δεν έχεις τα απαραίτητα δικαιώματα για αυτή την ενέργεια.", ephemeral=True
        )
        return False
    return True
