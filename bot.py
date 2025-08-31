import discord
from discord.ext import commands

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# === Fish prices dictionary ===
FISH_PRICES = {
    "Barracuda": 3850,
    "Calcan": 3500,
    "Dorada": 2345,
    "Merluciu": 2800,
    "Nisetru": 4025,
    "Piranha": 4900,
    "Tipar": 4550,
    "Anghila": 4200,
    "Rechin": 10000,
    "Ton": 8000,
    "Spada": 7500
}

# Store user baskets: { user_id: {fish: amount, ...} }
user_baskets = {}

# === Modal to ask amount for a fish ===
class FishAmountModal(discord.ui.Modal, title="Add Fish to Basket"):
    def __init__(self, fish):
        super().__init__()
        self.fish = fish
        self.amount = discord.ui.TextInput(
            label=f"How many {fish} did you catch?",
            placeholder="Enter a number",
            required=True
        )
        self.add_item(self.amount)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            amount = int(self.amount.value)
            basket = user_baskets.get(interaction.user.id, {})
            basket[self.fish] = basket.get(self.fish, 0) + amount
            user_baskets[interaction.user.id] = basket

            await interaction.response.send_message(
                f"✅ Added **{amount} {self.fish}** to your basket.\n"
                f"Current basket: {basket}",
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("❌ Please enter a valid number.", ephemeral=True)

# === Buttons (Fish + Calculate) ===
class FishButtons(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=None)
        self.user_id = user_id
        for fish in FISH_PRICES.keys():
            self.add_item(FishButton(fish, user_id))
        self.add_item(CalculateButton(user_id))

class FishButton(discord.ui.Button):
    def __init__(self, fish, user_id):
        super().__init__(label=fish, style=discord.ButtonStyle.primary)
        self.fish = fish
        self.user_id = user_id

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("❌ This menu isn’t for you.", ephemeral=True)
        await interaction.response.send_modal(FishAmountModal(self.fish))

class CalculateButton(discord.ui.Button):
    def __init__(self, user_id):
        super().__init__(label="CALCULATE TOTAL", style=discord.ButtonStyle.success)
        self.user_id = user_id

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("❌ This button isn’t for you.", ephemeral=True)

        basket = user_baskets.get(interaction.user.id, {})
        if not basket:
            return await interaction.response.send_message("🛒 Your basket is empty.", ephemeral=True)

        total = sum(FISH_PRICES[fish] * amount for fish, amount in basket.items())
        basket_str = "\n".join([f"- {fish}: {amount} × ${FISH_PRICES[fish]} = ${FISH_PRICES[fish]*amount}" for fish, amount in basket.items()])

        await interaction.response.send_message(
            f"🛒 **Your Basket:**\n{basket_str}\n\n💰 **Total Earnings: ${total}**",
            ephemeral=True
        )

        user_baskets.pop(interaction.user.id, None)

# === Slash command to open GUI ===
@bot.tree.command(name="fishcalc", description="Open the fish earnings calculator")
async def fishcalc(interaction: discord.Interaction):
    user_baskets[interaction.user.id] = {}
    await interaction.response.send_message(
        "🎣 Select the fish you caught (click multiple times to add). When done, press **CALCULATE TOTAL**:",
        view=FishButtons(interaction.user.id),
        ephemeral=True
    )

# === Bot startup ===
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} slash commands")
    except Exception as e:
        print(e)

import os
DISCORD_TOKEN = os.environ.get("DISCORD_TOKEN")
if not DISCORD_TOKEN:
    raise Exception("Please set your Discord bot token in the DISCORD_TOKEN environment variable.")

bot.run(DISCORD_TOKEN)
