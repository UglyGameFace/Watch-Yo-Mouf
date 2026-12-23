"""Independent Discord gateway. Voice capture is intentionally not active yet.

Do not add voice connection or moderation logic here before the DAVE receive,
consent/revocation, and single-owner migration contracts are implemented.
"""

from __future__ import annotations

import logging

import discord
from discord import app_commands

from .config import Settings
from .voice_readiness import probe_voice_stack
from .voice_bridge_client import private_bridge_status
from .voice_member_client import probe_member_eligibility
from .voice_llm_client import probe_private_ai
from .voice_worker import VoiceSTTWorker

log = logging.getLogger(__name__)


class MyConsentCanaryView(discord.ui.View):
    """A private staff-initiated probe of only the caller's existing agreement.

    No guild-wide scans, member enumeration, persistent views, or audio capture.
    A member's voice state is used only to choose the configured channel for
    this single explicitly clicked request.
    """

    def __init__(self, owner_id: int):
        super().__init__(timeout=180)
        self.owner_id = int(owner_id)

    # discord.py 2.7.1 dispatches the original buttons. Only the outbound
    # representation needs the new non-interactive collapsible (type 24).
    diagnostics: tuple[str, str, str] | None = None

    def has_components_v2(self) -> bool:
        return self.diagnostics is not None

    def to_components(self) -> list[dict]:
        rows = super().to_components()
        if self.diagnostics is None:
            return rows
        decoder, bridge, worker = self.diagnostics
        return [
            {"type": 10, "content": "## Watch Yo Mouf\nGateway online • Voice capture **not enabled** here.\nDank Shield owns Discord audio reception."},
            {"type": 24, "items": [
                {"label": "Voice readiness", "components": [
                    {"type": 10, "content": f"**Decoder** · {decoder}\n**Private bridge** · {bridge}\n**Offline speech worker** · {worker}"}]},
                {"label": "What these tests do", "components": [
                    {"type": 10, "content": "Consent checks only your existing agreement in the configured voice room. AI tests use a synthetic sentence. Neither starts recording or enforcement. Live DAVE and immediate revocation still need verification."}]},
            ]},
            *rows,
        ]

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        permitted = bool(
            interaction.guild is not None
            and interaction.user.id == self.owner_id
            and getattr(interaction.user.guild_permissions, "manage_guild", False)
        )
        if not permitted:
            await interaction.response.send_message(
                "Only the staff member who opened this private status can run the consent test.",
                ephemeral=True,
            )
        return permitted

    @discord.ui.button(label="Test My Consent", emoji="🔎", style=discord.ButtonStyle.secondary)
    async def check_my_consent(
        self, interaction: discord.Interaction, button: discord.ui.Button,
    ) -> None:
        """Explicit read-only network canary; does not join or inspect audio."""
        voice_channel = getattr(getattr(interaction.user, "voice", None), "channel", None)
        channel_id = int(getattr(voice_channel, "id", 0) or 0)
        if not channel_id or getattr(getattr(voice_channel, "guild", None), "id", None) != interaction.guild.id:
            await interaction.response.send_message(
                "Join the voice channel configured for Voice Safety, then tap this button again. "
                "This test reads settings only and does not listen or record.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        probe = await probe_member_eligibility(
            int(interaction.guild.id), int(interaction.user.id), channel_id,
        )
        eligibility = probe.eligibility
        if eligibility is None:
            message = (
                "⚠️ **Member consent check failed.** "
                f"Stage: **{probe.stage}**.\n"
                "The private status GET and member eligibility POST are separate checks. "
                "No audio was authorized."
            )
        else:
            consent = "recorded" if eligibility.consent_current else "not recorded"
            policy = "matches this VC" if eligibility.policy_matches else "not enabled for this VC"
            message = (
                "🔎 **Read-only Voice Safety test for your own account**\n"
                f"Voice-specific agreement: **{consent}**.\n"
                f"Dank Shield monitored-room configuration: **{policy}**.\n"
                "Voice capture: **OFF**. This is a point-in-time check only, not "
                "continuous revocation synchronization or a receiver lease."
            )
        await interaction.followup.send(message, ephemeral=True)

    @discord.ui.button(label="Test Private AI", emoji="🧠", style=discord.ButtonStyle.secondary)
    async def test_private_ai(
        self, interaction: discord.Interaction, button: discord.ui.Button,
    ) -> None:
        """Send a fixed nonmember test sentence; no voice or consent is accessed."""
        await interaction.response.defer(ephemeral=True, thinking=True)
        result = await probe_private_ai()
        label = (
            f"Decision: **{result.decision}**; category: **{result.category}**."
            if result.decision else "No model verdict."
        )
        await interaction.followup.send(
            "🧠 **Private RivaL Intelligence connectivity test**\n"
            f"Status: **{result.status}**.\n"
            f"{label}\n"
            "Test input is synthetic; no Discord voice, member transcripts, "
            "recording or enforcement were enabled.",
            ephemeral=True,
        )


def create_bot(settings: Settings) -> discord.AutoShardedClient:
    intents = discord.Intents.none()
    intents.guilds = True
    intents.voice_states = True

    options: dict[str, object] = {}
    if settings.shard_count is not None:
        options["shard_count"] = settings.shard_count
    if settings.shard_ids is not None:
        options["shard_ids"] = settings.shard_ids

    class WatchYoMoufBot(discord.AutoShardedClient):
        def __init__(self) -> None:
            super().__init__(intents=intents, **options)
            self.tree = app_commands.CommandTree(self)
            self.voice_worker = VoiceSTTWorker()

        async def setup_hook(self) -> None:
            # The worker listens only on Discloud's private VLAN and only
            # after explicit opt-in. No second Discord receiver is installed.
            try:
                await self.voice_worker.start()
            except (OSError, ValueError, RuntimeError):
                self.voice_worker.state = "configuration_error"
                log.warning("Local STT worker not available; monitoring stays off")
            if settings.sync_commands:
                synced = await self.tree.sync()
                log.info("Registered application commands count=%s", len(synced))

        async def close(self) -> None:
            await self.voice_worker.stop()
            await super().close()

        async def on_ready(self) -> None:
            log.info(
                "Watch Yo Mouf gateway online guilds=%s shards=%s voice_safety=disabled",
                len(self.guilds),
                self.shard_count,
            )

    bot = WatchYoMoufBot()

    @bot.tree.command(name="watchyo", description="Check Watch Yo Mouf's independent gateway status")
    @app_commands.guild_only()
    @app_commands.default_permissions(manage_guild=True)
    async def watchyo(interaction: discord.Interaction) -> None:
        if not interaction.guild or not getattr(interaction.user.guild_permissions, "manage_guild", False):
            await interaction.response.send_message("Manage Server permission is required.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        readiness = probe_voice_stack()
        bridge = await private_bridge_status()
        state = "ready for live testing" if readiness.ready else "blocked"
        view = MyConsentCanaryView(int(interaction.user.id))
        view.diagnostics = (f"{state} ({readiness.reason})", bridge, bot.voice_worker.state)
        try:
            await interaction.edit_original_response(view=view, allowed_mentions=discord.AllowedMentions.none())
        except discord.HTTPException as error:
            # Only an explicit invalid form response guarantees no edit landed.
            if error.status != 400 or error.code != 50035:
                raise
            decoder, bridge, worker = view.diagnostics
            view.diagnostics = None
            await interaction.edit_original_response(
                content=f"**Watch Yo Mouf** · Gateway online\nVoice capture not enabled here. Dank Shield receives audio."
                f"\nDecoder · {decoder}\nBridge · {bridge}\nWorker · {worker}\nRead-only consent and synthetic AI tests.",
                view=view, allowed_mentions=discord.AllowedMentions.none(),
            )

    return bot
