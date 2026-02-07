import discord
from discord.ext import commands
from discord import app_commands
import os
from dotenv import load_dotenv
from samp_client.client import SampClient

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
# ===== ROLE ID =====
ALLOWED_ROLE_ID = 1419421344679858246  # Role ID اللي عندو صلاحيات

def has_permission(interaction: discord.Interaction):
    return (interaction.user.id == interaction.guild.owner_id or 
            any(r.id == ALLOWED_ROLE_ID for r in interaction.user.roles))

# ===== MODAL للإعلان =====
class AnnounceModal(discord.ui.Modal, title="📢 إعلان جديد"):
    title_input = discord.ui.TextInput(label="عنوان الإعلان", style=discord.TextStyle.short)
    message = discord.ui.TextInput(label="نص الإعلان", style=discord.TextStyle.paragraph)
    image_url = discord.ui.TextInput(label="رابط الصورة (اختياري)", style=discord.TextStyle.short, required=False)
    channel_select = discord.ui.TextInput(label="القناة (ID أو mention)", style=discord.TextStyle.short)

    async def on_submit(self, interaction: discord.Interaction):
        target_channel = None
        if self.channel_select.value.startswith("<#") and self.channel_select.value.endswith(">"):
            channel_id = int(self.channel_select.value[2:-1])
            target_channel = interaction.guild.get_channel(channel_id)
        else:
            try:
                channel_id = int(self.channel_select.value)
                target_channel = interaction.guild.get_channel(channel_id)
            except:
                target_channel = None

        if not target_channel:
            return await interaction.response.send_message("⚠️ القناة غير صحيحة", ephemeral=True)

        embed = discord.Embed(
            title=self.title_input.value if self.title_input.value else "Los Angeles Role Play📢",
            description=self.message.value,
            color=discord.Color.gold()
        )

        # إذا المستخدم كتب رابط صورة، نستعملو
        if self.image_url.value:
            embed.set_image(url=self.image_url.value)

        # thumbnail ثابت ينجم يبقى كيف ما هو
        embed.set_thumbnail(url="https://image2url.com/r2/default/images/1770209252264-4c5884da-78d2-4196-9766-66ca9aa732a7.png")

        await target_channel.send(embed=embed)
        await interaction.followup.send(
            f"✅ تم نشر الإعلان بعنوان **{self.title_input.value}** في {target_channel.mention}",
            ephemeral=True
        )

# ===== FUNCTION TO QUERY SAMP SERVER =====
def query_samp(ip: str, port: int = 7777):
    try:
        with SampClient(address=ip, port=port) as client:
            info = client.get_server_info()
            if info is None:
                return None
            return info
    except Exception as e:
        print("Error:", e)
        return None

# ===== PANEL VIEW =====
class ControlPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="📢 Announce", style=discord.ButtonStyle.primary)
    async def announce_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not has_permission(interaction):
            return await interaction.response.send_message("⚠️ مسموح كان للـ Owner أو الـ Role المحدد", ephemeral=True)
        await interaction.response.send_modal(AnnounceModal())

    @discord.ui.button(label="🎙️ Join Voice", style=discord.ButtonStyle.success)
    async def joinvoice_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not has_permission(interaction):
            return await interaction.response.send_message("⚠️ مسموح كان للـ Owner أو الـ Role المحدد", ephemeral=True)
        if interaction.user.voice:
            channel = interaction.user.voice.channel
            await channel.connect()
            await interaction.response.send_message("🎙️ دخلت للقناة الصوتية", ephemeral=True)
        else:
            await interaction.response.send_message("⚠️ إنت موش في قناة صوتية", ephemeral=True)

    @discord.ui.button(label="👋 Leave Voice", style=discord.ButtonStyle.danger)
    async def leavevoice_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not has_permission(interaction):
            return await interaction.response.send_message("⚠️ مسموح كان للـ Owner أو الـ Role المحدد", ephemeral=True)
        if interaction.guild.voice_client:
            await interaction.guild.voice_client.disconnect()
            await interaction.response.send_message("👋 خرجت من القناة الصوتية", ephemeral=True)
        else:
            await interaction.response.send_message("⚠️ البوت موش في قناة صوتية", ephemeral=True)

    @discord.ui.button(label="🎮 Server Info", style=discord.ButtonStyle.secondary)
    async def serverinfo_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not has_permission(interaction):
            return await interaction.response.send_message("⚠️ مسموح كان للـ Owner أو الـ Role المحدد", ephemeral=True)

        ip = "51.75.73.28"   # IP متاع السيرفر
        port = 7096          # Port متاع السيرفر

        info = query_samp(ip, port)
        if not info:
            return await interaction.response.send_message("❌ السيرفر ما ردش على الاستعلام أو رجّع بيانات فارغة", ephemeral=True)

        embed = discord.Embed(
            title="🎮 SAMP Server Info",
            color=discord.Color.blue()
        )
        embed.add_field(name="Hostname", value=info.hostname if info.hostname else "N/A", inline=False)
        embed.add_field(name="Gamemode", value=info.gamemode if info.gamemode else "N/A", inline=True)
        embed.add_field(name="Players", value=f"{info.players}/{info.max_players}", inline=True)

        await interaction.response.send_message(embed=embed, ephemeral=True)

# ===== SLASH COMMAND TO SHOW PANEL =====
@bot.tree.command(name="panel", description="🎛️ لوحة التحكم للإعلان والصوت والسيرفر")
async def panel(interaction: discord.Interaction):
    if not has_permission(interaction):
        return await interaction.response.send_message("⚠️ مسموح كان للـ Owner أو الـ Role المحدد", ephemeral=True)
    view = ControlPanel()
    await interaction.response.send_message("🎛️ لوحة التحكم:", view=view)

# ===== EXTRA COMMANDS =====
@bot.tree.command(name="ping", description="📡 قياس سرعة استجابة البوت")
async def ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"📡 Pong! Latency: {latency}ms", ephemeral=True)

@bot.tree.command(name="userinfo", description="ℹ️ معلومات على عضو")
@app_commands.describe(member="اختار العضو")
async def userinfo(interaction: discord.Interaction, member: discord.Member):
    embed = discord.Embed(title=f"ℹ️ User Info: {member}", color=discord.Color.green())
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
    embed.set_thumbnail(url=member.avatar.url if member.avatar else None)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="serverstats", description="📊 إحصائيات السيرفر")
async def serverstats(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(title="📊 Server Stats", color=discord.Color.purple())
    embed.add_field(name="Server Name", value=guild.name, inline=False)
    embed.add_field(name="Owner", value=guild.owner, inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Text Channels", value=len(guild.text_channels), inline=True)
    embed.add_field(name="Voice Channels", value=len(guild.voice_channels), inline=True)
    embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="say", description="🗣️ البوت يكتب رسالة بالنيابة عليك")
@app_commands.describe(message="النص اللي تحب البوت يكتبو")
async def say(interaction: discord.Interaction, message: str):
    if not has_permission(interaction):
        return await interaction.response.send_message("⚠️ مسموح كان للـ Owner أو الـ Role المحدد", ephemeral=True)
    await interaction.channel.send(f"🗣️ {message}")
    await interaction.response.send_message("✅ تم إرسال الرسالة", ephemeral=True)

# ===== SYNC SLASH COMMANDS =====
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"✅ Logged in as {bot.user}")

bot.run(TOKEN)