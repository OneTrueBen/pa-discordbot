import logging

import discord
from discord.ext import commands
from discord import app_commands
from quotes import Quotes
from modrole import ModRoles
from mutes import Mutes
from ranked_polls import RankedChoicePolls
from models import Session

log = logging.getLogger('commands')

intents = discord.Intents.default()
intents.members = True


class LoggingCommandTree(app_commands.CommandTree):
    """CommandTree that logs every command failure with a full traceback."""
    async def on_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        command = interaction.command
        name = command.qualified_name if command else '(unknown command)'
        user = f"{interaction.user} ({interaction.user.id})"
        location = f"guild {interaction.guild_id} channel {interaction.channel_id}"

        if isinstance(error, app_commands.CheckFailure):
            log.warning("/%s check failed for %s in %s: %r", name, user, location, error)
            if not interaction.response.is_done():
                try:
                    await interaction.response.send_message(
                        "❌ You don't have permission to use this command.", ephemeral=True
                    )
                except discord.HTTPException:
                    pass
            return

        log.error("/%s failed for %s in %s", name, user, location, exc_info=error)
        try:
            if interaction.response.is_done():
                await interaction.followup.send(
                    "❌ Something went wrong running that command. Check the logs.", ephemeral=True
                )
            else:
                await interaction.response.send_message(
                    "❌ Something went wrong running that command. Check the logs.", ephemeral=True
                )
        except discord.HTTPException:
            pass


client = commands.Bot(command_prefix="*", intents=intents, tree_cls=LoggingCommandTree)
session = Session()

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')
    
    # Sync application commands
    try:
        synced = await client.tree.sync()
        print(f'Synced {len(synced)} application commands')
    except Exception as e:
        print(f'Error syncing commands: {e}')

@client.event
async def on_app_command_completion(interaction: discord.Interaction, command: app_commands.Command | app_commands.ContextMenu):
    log.info(
        "/%s completed by %s (%s) in guild %s channel %s",
        command.qualified_name, interaction.user, interaction.user.id,
        interaction.guild_id, interaction.channel_id
    )

# Remove on_command_error handler as slash commands use interaction.response

async def setup_cogs():
    await client.add_cog(Quotes(client))
    await client.add_cog(ModRoles(client))
    await client.add_cog(Mutes(client))
    await client.add_cog(RankedChoicePolls(client))

client.setup_cogs = setup_cogs
