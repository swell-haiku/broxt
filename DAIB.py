import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import threading
import discord
from discord import ui
import requests
import asyncio
from collections import deque
import random
import os
import time
import json
import math

# =========================
# GLOBALS & STORAGE
# =========================

bot = None
bot_thread = None
running = False

user_limits = {}
DEFAULT_LIMIT = 17

activated_users = {}
regeneration_trackers = set()

DISCORD_TOKEN = ""
OPENROUTER_API_KEY = ""

AUTHORIZED_USERS = {1507727597428146317}
TARGET_CHANNEL_ID = 1517569331255312607

BOT_MODE = "normal"
STEALTH_MODE = False
FORCED_MESSAGE = None
LAST_CHANNEL = None
LAST_USER_VOICE_STATE = None

SOUNDS_DIR = "sounds"
channel_active_users = {}

active_trades = {}
pending_takes = {}
pending_gives = {}

# Role Shop System
ROLE_SHOP_FILE = "role_shop.json"
role_shop = {}
user_inventory = {}

# Tradeable Roles
TRADEABLE_ROLES_FILE = "tradeable_roles.json"
tradeable_roles = {}

# Sellable Roles
SELLABLE_ROLES_FILE = "sellable_roles.json"
sellable_roles = {}

TRADE_STATUS_FILE = "trade_status.json"
user_trade_settings = {}

ECONOMY_FILE = "economy.json"
user_wallets = {}
user_permissions = {}

USER_SETTINGS_FILE = "user_settings.json"
user_settings = {}

# Bot Personality
BOT_PERSONALITY = "You are XBot. No AI assistant behavior. No roleplay actions."
PERSONALITY_FILE = "personality.json"

# Channel IDs
ABILITIES_SHOP_CHANNEL_ID = 1517627115208441916
ROLES_SHOP_CHANNEL_ID = 1517627756907593738
TRADE_CHANNEL_ID = 1517627548173861074
AUCTION_CHANNEL_ID = 1518022381678104616
AUCTION_APPROVAL_CHANNEL_ID = 1518023066779783239
AUCTION_PUBLIC_CHANNEL_ID = 1518021828801593555
AUCTION_LOG_CHANNEL_ID = 1518021828801593555

# Auction System
active_auctions = {}
pending_auctions = {}
auction_queue = []
auction_bids_history = {}
auction_messages = {}
auction_tax_settings = {}
auction_dev_bid = {}

# Role-based coin flip limits
COINFLIP_LIMITS = {
    0: 50,
    1: 50,
    2: 100,
    3: 150
}

# Load all persistent data
def load_all_data():
    global role_shop, user_inventory, user_trade_settings, user_wallets, user_permissions, user_limits, tradeable_roles, sellable_roles, BOT_PERSONALITY, user_settings
    
    if os.path.exists(ROLE_SHOP_FILE):
        try:
            with open(ROLE_SHOP_FILE, "r") as f:
                role_shop = json.load(f)
        except Exception as e:
            print("Failed to load role shop:", e)
    
    if os.path.exists(TRADEABLE_ROLES_FILE):
        try:
            with open(TRADEABLE_ROLES_FILE, "r") as f:
                tradeable_roles = json.load(f)
        except Exception as e:
            print("Failed to load tradeable roles:", e)
    
    if os.path.exists(SELLABLE_ROLES_FILE):
        try:
            with open(SELLABLE_ROLES_FILE, "r") as f:
                sellable_roles = json.load(f)
        except Exception as e:
            print("Failed to load sellable roles:", e)
    
    if os.path.exists("user_inventory.json"):
        try:
            with open("user_inventory.json", "r") as f:
                data = json.load(f)
                user_inventory = {int(k): v for k, v in data.items()}
        except Exception as e:
            print("Failed to load user inventory:", e)
    
    if os.path.exists(TRADE_STATUS_FILE):
        try:
            with open(TRADE_STATUS_FILE, "r") as f:
                data = json.load(f)
                user_trade_settings = {int(k): v for k, v in data.items()}
        except Exception as e:
            print("Failed to load trade settings:", e)
    
    if os.path.exists(ECONOMY_FILE):
        try:
            with open(ECONOMY_FILE, "r") as f:
                data = json.load(f)
                user_wallets = {int(k): v for k, v in data.get("wallets", {}).items()}
                user_permissions = {int(k): v for k, v in data.get("permissions", {}).items()}
                user_limits = {int(k): v for k, v in data.get("limits", {}).items()}
        except Exception as e:
            print("Failed to load economy:", e)
    
    if os.path.exists(USER_SETTINGS_FILE):
        try:
            with open(USER_SETTINGS_FILE, "r") as f:
                data = json.load(f)
                user_settings = {int(k): v for k, v in data.items()}
        except Exception as e:
            print("Failed to load user settings:", e)
    
    if os.path.exists(PERSONALITY_FILE):
        try:
            with open(PERSONALITY_FILE, "r") as f:
                data = json.load(f)
                BOT_PERSONALITY = data.get("personality", BOT_PERSONALITY)
        except Exception as e:
            print("Failed to load personality:", e)

load_all_data()

def save_role_shop():
    try:
        with open(ROLE_SHOP_FILE, "w") as f:
            json.dump(role_shop, f, indent=2)
    except Exception as e:
        print("Failed to save role shop:", e)

def save_tradeable_roles():
    try:
        with open(TRADEABLE_ROLES_FILE, "w") as f:
            json.dump(tradeable_roles, f, indent=2)
    except Exception as e:
        print("Failed to save tradeable roles:", e)

def save_sellable_roles():
    try:
        with open(SELLABLE_ROLES_FILE, "w") as f:
            json.dump(sellable_roles, f, indent=2)
    except Exception as e:
        print("Failed to save sellable roles:", e)

def save_user_inventory():
    try:
        with open("user_inventory.json", "w") as f:
            json.dump({str(k): v for k, v in user_inventory.items()}, f, indent=2)
    except Exception as e:
        print("Failed to save user inventory:", e)

def save_trade_settings():
    try:
        with open(TRADE_STATUS_FILE, "w") as f:
            json.dump({str(k): v for k, v in user_trade_settings.items()}, f, indent=2)
    except Exception as e:
        print("Failed to save trade settings:", e)

def save_economy():
    try:
        with open(ECONOMY_FILE, "w") as f:
            json.dump({
                "wallets": {str(k): v for k, v in user_wallets.items()},
                "permissions": {str(k): v for k, v in user_permissions.items()},
                "limits": {str(k): v for k, v in user_limits.items()}
            }, f)
    except Exception as e:
        print("Failed to save economy:", e)

def save_user_settings():
    try:
        with open(USER_SETTINGS_FILE, "w") as f:
            json.dump({str(k): v for k, v in user_settings.items()}, f, indent=2)
    except Exception as e:
        print("Failed to save user settings:", e)

def save_personality():
    try:
        with open(PERSONALITY_FILE, "w") as f:
            json.dump({"personality": BOT_PERSONALITY}, f)
    except Exception as e:
        print("Failed to save personality:", e)

def get_coins(uid):
    if uid not in user_wallets:
        user_wallets[uid] = 0
        save_economy()
    return user_wallets[uid]

def add_coins(uid, amount):
    user_wallets[uid] = max(0, get_coins(uid) + amount)
    save_economy()

def check_permission(uid, perm_node):
    if uid in AUTHORIZED_USERS:
        return True
    if uid not in user_permissions:
        return False
    return user_permissions[uid].get(perm_node, False)

def grant_permission(uid, perm_node, value=True):
    if uid not in user_permissions:
        user_permissions[uid] = {}
    user_permissions[uid][perm_node] = value
    save_economy()

def get_user_settings(uid):
    if uid not in user_settings:
        user_settings[uid] = {
            "inventory_visibility": "public",
            "trading_status": "allowed",
            "hide_name": False,
            "hidenamebids": False
        }
        save_user_settings()
    return user_settings[uid]

def update_user_settings(uid, key, value):
    settings = get_user_settings(uid)
    settings[key] = value
    user_settings[uid] = settings
    save_user_settings()

def get_user_coinflip_limit(member):
    max_plus_count = 0
    for role in member.roles:
        role_name = role.name
        plus_count = 0
        for i in range(len(role_name) - 1, -1, -1):
            if role_name[i] == '+' or role_name[i] == '＋':
                plus_count += 1
            else:
                break
        max_plus_count = max(max_plus_count, plus_count)
    
    return COINFLIP_LIMITS.get(max_plus_count, 50)

# =========================
# MEMORY SYSTEM
# =========================

memory = {}

def get_memory(channel_id):
    if channel_id not in memory:
        memory[channel_id] = deque(maxlen=30)
    return memory[channel_id]

def format_memory(channel_id):
    return "\n".join(get_memory(channel_id))

# =========================
# PERSONALITY SYSTEM
# =========================

def get_personality():
    return BOT_PERSONALITY

# =========================
# AI FUNCTION (TEXT ONLY)
# =========================

def ask_ai(api_key, prompt, is_authorized, channel_id, uid=None, autonomous=False):
    global BOT_MODE

    if not api_key or api_key.strip() == "":
        print("ERROR: OPENROUTER_API_KEY is not set!")
        return "AI error 💀"

    mode_text = {
        "normal": "NORMAL MODE",
        "chill": "CHILL MODE: calm",
        "aggressive": "AGGRESSIVE MODE: dominant"
    }[BOT_MODE]

    history = format_memory(channel_id)
    personality = get_personality()

    friendship_status = ""
    if uid and check_permission(uid, "friendship"):
        friendship_status = "\nNOTIFICATION: The current user interacting with you bought 'Friendship' from your shop. Treat them like an absolute close friend, homie, or VIP."

    system_behavior = (
        f"{mode_text}\n"
        f"{personality}\n\n"
        "You are Bart.\n"
        "You remember recent conversation history.\n"
        "You can see usernames, displaynames, mentions, replies, channel names.\n"
        f"Talk casually like a genuine Discord user. Use slang, lowercase, or typos if it fits your vibe.{friendship_status}\n"
        "CRITICAL: You are allowed and encouraged to tag/mention users using <@user_id> if you want to get their attention, call them out, or reply directly to them.\n"
    )

    if autonomous:
        system_behavior += "CONTEXT: You are sending this message completely unprompted out of nowhere because you felt like talking."
    else:
        system_behavior += "Talk casually like a Discord user."

    user_content = f"CHAT HISTORY:\n{history}\n\nUSER PROMPT / CONTEXT:\n{prompt}"

    try:
        print(f"[DEBUG] Sending AI request with API key: {api_key[:10]}...")
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost",
                "X-Title": "XBot"
            },
            json={
                "model": "google/gemini-2.5-flash", 
                "max_tokens": 100,  
                "messages": [
                    {
                        "role": "system",
                        "content": system_behavior
                    },
                    {
                        "role": "user",
                        "content": user_content
                    }
                ]
            },
            timeout=30
        )

        print(f"[DEBUG] Response status code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"[ERROR] API returned non-200 status: {response.status_code}")
            return "AI error 💀"

        data = response.json()
        
        if "choices" not in data or not data["choices"]:
            print(f"[ERROR] No choices in response: {data}")
            return "AI error 💀"

        choice = data["choices"][0]
        
        message_content = None
        
        if "message" in choice and isinstance(choice["message"], dict):
            message_content = choice["message"].get("content")
        
        elif "delta" in choice and isinstance(choice["delta"], dict):
            message_content = choice["delta"].get("content")
        
        if not message_content or (isinstance(message_content, str) and message_content.strip() == ""):
            print(f"[ERROR] Empty or missing message content")
            return "AI error 💀"

        return message_content

    except Exception as e:
        print(f"[ERROR] AI request failed: {e}")
        return "AI error 💀"

# =========================
# AUCTION SYSTEM - INTERACTIVE DASHBOARD
# =========================

class BidInputModal(ui.Modal):
    def __init__(self, role_code, current_highest_bid, bot_client):
        super().__init__(title="Place a Bid")
        self.role_code = role_code
        self.current_highest_bid = current_highest_bid
        self.bot_client = bot_client
        
        self.bid_input = ui.TextInput(
            label="Bid Amount",
            placeholder=f"Enter bid higher than {current_highest_bid}",
            required=True
        )
        self.add_item(self.bid_input)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            bid_amount = int(self.bid_input.value)
        except ValueError:
            await interaction.response.send_message("❌ Please enter a valid number!", ephemeral=True)
            return
        
        if bid_amount <= 0:
            await interaction.response.send_message(f"❌ Bid must be higher than 0!", ephemeral=True)
            return
        
        if bid_amount <= self.current_highest_bid:
            await interaction.response.send_message(f"❌ Bid must be higher than current highest bid ({self.current_highest_bid})!", ephemeral=True)
            return
        
        if bid_amount in auction_bids_history.get(self.role_code, set()):
            await interaction.response.send_message("❌ This bid amount is already taken!", ephemeral=True)
            return
        
        user_coins = get_coins(interaction.user.id)
        if user_coins < bid_amount:
            await interaction.response.send_message(f"❌ You don't have enough coins! You have {user_coins}, need {bid_amount}.", ephemeral=True)
            return
        
        # Show confirmation prompt
        view = BidConfirmationView(self.role_code, interaction.user.id, bid_amount, self.bot_client)
        await interaction.response.send_message(
            f"💰 **Confirm Bid: {bid_amount} Coins**",
            view=view,
            ephemeral=True
        )

class BidConfirmationView(ui.View):
    def __init__(self, role_code, user_id, bid_amount, bot_client):
        super().__init__(timeout=60)
        self.role_code = role_code
        self.user_id = user_id
        self.bid_amount = bid_amount
        self.bot_client = bot_client
    
    @ui.button(label="✅ Confirm", style=discord.ButtonStyle.green)
    async def confirm(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ This isn't your bid!", ephemeral=True)
            return
        
        try:
            if self.role_code not in active_auctions:
                await interaction.response.send_message("❌ Auction not found!", ephemeral=True)
                return
            
            auction_data = active_auctions[self.role_code]
            bids = auction_data.get("bids", {})
            
            # Update bid
            if self.user_id in bids:
                old_bid = bids[self.user_id]
                if self.role_code in auction_bids_history:
                    auction_bids_history[self.role_code].discard(old_bid)
                add_coins(self.user_id, old_bid)
            
            bids[self.user_id] = self.bid_amount
            if self.role_code not in auction_bids_history:
                auction_bids_history[self.role_code] = set()
            auction_bids_history[self.role_code].add(self.bid_amount)
            add_coins(self.user_id, -self.bid_amount)
            
            await interaction.response.defer()
            
            # Update auction embed
            await update_auction_embed(self.bot_client, self.role_code)
        
        except Exception as e:
            print(f"Error confirming bid: {e}")
            try:
                await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)
            except:
                pass
    
    @ui.button(label="❌ Cancel", style=discord.ButtonStyle.red)
    async def cancel(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ This isn't your bid!", ephemeral=True)
            return
        
        await interaction.response.defer()

class BidButtonView(ui.View):
    def __init__(self, role_code, starting_bid, bot_client):
        super().__init__(timeout=None)
        self.role_code = role_code
        self.starting_bid = starting_bid
        self.bot_client = bot_client
    
    @ui.button(label="💰 Place Bid", style=discord.ButtonStyle.primary)
    async def place_bid(self, interaction: discord.Interaction, button: ui.Button):
        if self.role_code not in active_auctions:
            await interaction.response.send_message("❌ Auction not found!", ephemeral=True)
            return
        
        auction_data = active_auctions[self.role_code]
        bids = auction_data.get("bids", {})
        current_highest = self.starting_bid
        
        if bids:
            current_highest = max(bids.values())
        
        modal = BidInputModal(self.role_code, current_highest, self.bot_client)
        await interaction.response.send_modal(modal)

class SetDevBidView(ui.View):
    def __init__(self, role_code, role_name, min_bid, bot_instance):
        super().__init__(timeout=None)
        self.role_code = role_code
        self.role_name = role_name
        self.min_bid = min_bid
        self.bot_instance = bot_instance
    
    @ui.button(label="💰 Set Dev Bid", style=discord.ButtonStyle.primary)
    async def set_dev_bid(self, interaction: discord.Interaction, button: ui.Button):
        modal = SetDevBidModal(self.role_code, self.role_name, self.bot_instance)
        await interaction.response.send_modal(modal)
    
    @ui.button(label="⏭️ Continue Without Bid", style=discord.ButtonStyle.secondary)
    async def no_dev_bid(self, interaction: discord.Interaction, button: ui.Button):
        auction_dev_bid[self.role_code] = 0
        auction_tax_settings[self.role_code] = False
        await interaction.response.defer()
        await start_auction_in_public(self.bot_instance, self.role_code, self.min_bid)

class SetDevBidModal(ui.Modal):
    def __init__(self, role_code, role_name, bot_instance):
        super().__init__(title="Set Dev Bid Threshold")
        self.role_code = role_code
        self.role_name = role_name
        self.bot_instance = bot_instance
        
        self.bid_input = ui.TextInput(
            label="Dev Bid Amount",
            placeholder="Enter amount users must bid more than for taxes",
            required=True
        )
        self.add_item(self.bid_input)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            dev_bid = int(self.bid_input.value)
        except ValueError:
            await interaction.response.send_message("❌ Please enter a valid number!", ephemeral=True)
            return
        
        if dev_bid <= 0:
            await interaction.response.send_message("❌ Dev bid must be higher than 0!", ephemeral=True)
            return
        
        auction_dev_bid[self.role_code] = dev_bid
        
        # Now ask about taxes
        tax_view = BidTaxChoiceView(self.role_code, dev_bid, self.bot_instance)
        await interaction.response.send_message(
            f"✅ Dev bid set to **{dev_bid} Coins**\n\n"
            f"Do you want to enable taxes? Players bidding more than {dev_bid} will lose coins as tax (10% of excess).",
            view=tax_view,
            ephemeral=True
        )

class BidTaxChoiceView(ui.View):
    def __init__(self, role_code, dev_bid, bot_instance):
        super().__init__(timeout=None)
        self.role_code = role_code
        self.dev_bid = dev_bid
        self.bot_instance = bot_instance
    
    @ui.button(label="✅ Enable Taxes", style=discord.ButtonStyle.green)
    async def with_taxes(self, interaction: discord.Interaction, button: ui.Button):
        auction_tax_settings[self.role_code] = True
        await interaction.response.defer()
        await start_auction_in_public(self.bot_instance, self.role_code, self.dev_bid)
    
    @ui.button(label="❌ Disable Taxes", style=discord.ButtonStyle.red)
    async def no_taxes(self, interaction: discord.Interaction, button: ui.Button):
        auction_tax_settings[self.role_code] = False
        await interaction.response.defer()
        await start_auction_in_public(self.bot_instance, self.role_code, self.dev_bid)

class AuctionApprovalView(ui.View):
    def __init__(self, auction_id, user_id, role_code, role_name, min_bid, bot_instance):
        super().__init__(timeout=None)
        self.auction_id = auction_id
        self.user_id = user_id
        self.role_code = role_code
        self.role_name = role_name
        self.min_bid = min_bid
        self.bot_instance = bot_instance
    
    @ui.button(label="✅ Approve", style=discord.ButtonStyle.green)
    async def approve_button(self, interaction: discord.Interaction, button: ui.Button):
        try:
            if self.auction_id not in pending_auctions:
                await interaction.response.send_message("❌ Auction not found!", ephemeral=True)
                return
            
            auction_data = pending_auctions[self.auction_id]
            active_auctions[self.role_code] = auction_data
            del pending_auctions[self.auction_id]
            
            if self.role_code not in auction_bids_history:
                auction_bids_history[self.role_code] = set()
            
            await interaction.response.defer()
            
            # Send message to approval channel to set dev bid
            approval_channel = self.bot_instance.get_channel(AUCTION_APPROVAL_CHANNEL_ID)
            if approval_channel:
                view = SetDevBidView(self.role_code, self.role_name, self.min_bid, self.bot_instance)
                await approval_channel.send(
                    f"✅ **Auction `{self.role_code}` Approved!**\n"
                    f"🏆 **Role:** {self.role_name}\n"
                    f"💰 **Minimum Bid:** {self.min_bid} Coins\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"Click below to set the dev bid threshold (if bids exceed this, taxes apply):",
                    view=view
                )
            
        except Exception as e:
            print(f"Error approving auction: {e}")
            try:
                await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)
            except:
                pass
    
    @ui.button(label="❌ Decline", style=discord.ButtonStyle.red)
    async def decline_button(self, interaction: discord.Interaction, button: ui.Button):
        try:
            if self.auction_id in pending_auctions:
                del pending_auctions[self.auction_id]
                
                try:
                    user = await self.bot_instance.fetch_user(self.user_id)
                    await user.send(f"❌ Your auction request for **{self.role_name}** has been **DECLINED** by the devs.")
                except:
                    pass
            
            await interaction.response.defer()
            
            # Process next queued auction immediately
            await process_next_auction(self.bot_instance)
            
        except Exception as e:
            print(f"Error declining auction: {e}")
            try:
                await interaction.response.send_message(f"❌ Error: {str(e)}", ephemeral=True)
            except:
                pass

async def start_auction_in_public(bot, role_code, starting_bid):
    """Start the auction in the public channel"""
    try:
        if role_code not in active_auctions:
            return
        
        auction_data = active_auctions[role_code]
        auction_data["starting_bid"] = starting_bid
        
        # Start timer
        timer_task = asyncio.create_task(auction_timer(bot, role_code, 300))
        active_auctions[role_code]["timer_task"] = timer_task
        
        # Send to public channel
        public_channel = bot.get_channel(AUCTION_PUBLIC_CHANNEL_ID)
        if public_channel:
            role_info = role_shop.get(role_code, {})
            view = BidButtonView(role_code, starting_bid, bot)
            embed = create_auction_embed(role_code, role_info.get('role_name', 'Unknown'), starting_bid, starting_bid, "No bids yet")
            msg = await public_channel.send(embed=embed, view=view)
            auction_messages[role_code] = msg.id
        
        await process_next_auction(bot)
    
    except Exception as e:
        print(f"Error starting auction in public: {e}")

def create_auction_embed(role_code, role_name, starting_bid, current_bid, highest_bidder_name):
    """Create auction embed"""
    embed = discord.Embed(
        title=f"🏆 AUCTION: {role_name}",
        description=f"Role Code: `{role_code}`",
        color=discord.Color.gold()
    )
    embed.add_field(name="🎁 Prize", value=role_name, inline=False)
    embed.add_field(name="💰 Minimum Bid", value=f"`{starting_bid} Coins`", inline=True)
    embed.add_field(name="📊 Current Bid", value=f"`{current_bid} Coins`", inline=True)
    embed.add_field(name="👤 Highest Bidder", value=highest_bidder_name, inline=False)
    embed.add_field(name="⏱️ Time Remaining", value="`5 Minutes`", inline=True)
    embed.set_footer(text="Click the button below to place a bid!")
    return embed

async def update_auction_embed(bot, role_code):
    """Update auction embed with current highest bid"""
    if role_code not in active_auctions or role_code not in auction_messages:
        return
    
    auction_data = active_auctions[role_code]
    bids = auction_data.get("bids", {})
    
    if not bids:
        return
    
    highest_bidder_uid = max(bids, key=bids.get)
    highest_bid = bids[highest_bidder_uid]
    
    if role_code not in role_shop:
        return
    
    role_info = role_shop[role_code]
    starting_bid = auction_data.get("starting_bid", 0)
    
    # Get bidder name
    bidder_name = "Anonymous"
    for guild in bot.guilds:
        bidder = guild.get_member(highest_bidder_uid)
        if bidder:
            bidder_settings = get_user_settings(highest_bidder_uid)
            if bidder_settings.get("hidenamebids", False):
                bidder_name = "Anonymous"
            else:
                bidder_name = bidder.display_name
            break
    
    # Create updated embed
    embed = create_auction_embed(role_code, role_info['role_name'], starting_bid, highest_bid, bidder_name)
    
    try:
        channel = bot.get_channel(AUCTION_PUBLIC_CHANNEL_ID)
        if channel:
            msg = await channel.fetch_message(auction_messages[role_code])
            await msg.edit(embed=embed)
    except Exception as e:
        print(f"Error updating embed: {e}")

async def process_next_auction(bot):
    """Process the next queued auction"""
    if not auction_queue:
        return
    
    next_auction = auction_queue.pop(0)
    auction_id = next_auction["auction_id"]
    user_id = next_auction["user_id"]
    role_code = next_auction["role_code"]
    role_name = next_auction["role_name"]
    min_bid = next_auction["min_bid"]
    
    # Send to approval channel
    approval_channel = bot.get_channel(AUCTION_APPROVAL_CHANNEL_ID)
    if approval_channel:
        view = AuctionApprovalView(auction_id, user_id, role_code, role_name, min_bid, bot)
        await approval_channel.send(
            f"🔔 **NEW AUCTION REQUEST**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 **User:** <@{user_id}>\n"
            f"📦 **Role:** {role_name}\n"
            f"💰 **Min Bid (Role Cost + 200):** {min_bid} Coins\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"*Click below to approve or decline this auction.*",
            view=view
        )

async def auction_timer(bot, role_code, duration_seconds=300):
    """Auction timer"""
    global active_auctions, auction_bids_history
    
    try:
        await asyncio.sleep(duration_seconds)
        
        if role_code not in active_auctions:
            return
        
        auction_data = active_auctions[role_code]
        bids = auction_data.get("bids", {})
        starting_bid = auction_data.get("starting_bid", 0)
        dev_bid = auction_dev_bid.get(role_code, 0)
        has_taxes = auction_tax_settings.get(role_code, False)
        
        channel = bot.get_channel(AUCTION_PUBLIC_CHANNEL_ID)
        log_channel = bot.get_channel(AUCTION_LOG_CHANNEL_ID)
        
        if not channel:
            if role_code in active_auctions:
                del active_auctions[role_code]
            if role_code in auction_bids_history:
                del auction_bids_history[role_code]
            return
        
        if not bids:
            await channel.send(f"❌ **Auction Ended for `{role_code}`** - No bids received.")
            if role_code in active_auctions:
                del active_auctions[role_code]
            if role_code in auction_bids_history:
                del auction_bids_history[role_code]
            await process_next_auction(bot)
            return
        
        highest_bidder_uid = max(bids, key=bids.get)
        highest_bid_amount = bids[highest_bidder_uid]
        
        if role_code not in role_shop:
            await channel.send(f"❌ **Auction Ended for `{role_code}`** - Role not found in shop.")
            if role_code in active_auctions:
                del active_auctions[role_code]
            if role_code in auction_bids_history:
                del auction_bids_history[role_code]
            await process_next_auction(bot)
            return
        
        role_info = role_shop[role_code]
        role_id = role_info["role_id"]
        initiator_uid = auction_data.get("initiator_uid")
        
        try:
            winner = None
            guild = None
            initiator = None
            
            for g in bot.guilds:
                winner = g.get_member(highest_bidder_uid)
                if initiator_uid:
                    initiator = g.get_member(initiator_uid)
                if winner:
                    guild = g
                    break
            
            if not winner or not guild:
                await channel.send(f"❌ **Auction Error** - Could not find winner in guild.")
                if role_code in active_auctions:
                    del active_auctions[role_code]
                if role_code in auction_bids_history:
                    del auction_bids_history[role_code]
                await process_next_auction(bot)
                return
            
            role = guild.get_role(role_id)
            if not role:
                await channel.send(f"❌ **Auction Error** - Role not found in guild.")
                if role_code in active_auctions:
                    del active_auctions[role_code]
                if role_code in auction_bids_history:
                    del auction_bids_history[role_code]
                await process_next_auction(bot)
                return
            
            # Remove role from initiator if they had it
            if initiator and role in initiator.roles:
                await initiator.remove_roles(role, reason="Role auctioned off")
            
            # Give role to winner
            await winner.add_roles(role, reason="Won auction")
            
            # Calculate taxes if enabled and bid exceeds dev bid
            tax_amount = 0
            if has_taxes and highest_bid_amount > dev_bid:
                bid_difference = highest_bid_amount - dev_bid
                tax_rate = 0.10
                tax_amount = int(bid_difference * tax_rate)
                add_coins(highest_bidder_uid, -tax_amount)
            
            # Give coins to initiator
            if initiator_uid:
                add_coins(initiator_uid, highest_bid_amount)
            
            winner_name = winner.display_name
            
            # Send completion message
            tax_info = f"\n⚠️ **Tax Applied:** {tax_amount} Coins (10% on bid excess over {dev_bid})" if tax_amount > 0 else ""
            await channel.send(
                f"🏆 **Auction Ended for `{role_code}`**\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 **Winner:** {winner_name}\n"
                f"💰 **Winning Bid:** {highest_bid_amount} Coins"
                f"{tax_info}\n"
                f"🎁 **Prize:** {role_info['role_name']}\n"
                f"━━━━━━━━━━━━━━━━━━━━━━"
            )
            
            # Send receipt to log channel
            if log_channel:
                receipt_embed = discord.Embed(
                    title="🏆 Auction Receipt",
                    color=discord.Color.gold()
                )
                receipt_embed.add_field(name="Winner", value=f"{winner_name} (<@{highest_bidder_uid}>)", inline=False)
                receipt_embed.add_field(name="Role", value=role_info['role_name'], inline=True)
                receipt_embed.add_field(name="Winning Bid", value=f"{highest_bid_amount} Coins", inline=True)
                if tax_amount > 0:
                    receipt_embed.add_field(name="Tax Deducted", value=f"{tax_amount} Coins", inline=True)
                receipt_embed.add_field(name="Timestamp", value=f"<t:{int(time.time())}:F>", inline=False)
                
                await log_channel.send(embed=receipt_embed)
        
        except Exception as e:
            print(f"Error processing auction: {e}")
            await channel.send(f"❌ **Auction Error for `{role_code}`** - {str(e)}")
        
        if role_code in active_auctions:
            del active_auctions[role_code]
        if role_code in auction_bids_history:
            del auction_bids_history[role_code]
        if role_code in auction_tax_settings:
            del auction_tax_settings[role_code]
        if role_code in auction_dev_bid:
            del auction_dev_bid[role_code]
        
        await process_next_auction(bot)
    
    except asyncio.CancelledError:
        pass
    except Exception as e:
        print(f"Auction timer error: {e}")

# =========================
# DISCORD BOT
# =========================

def start_bot():
    global bot, STEALTH_MODE, FORCED_MESSAGE, LAST_CHANNEL

    if not os.path.exists(SOUNDS_DIR):
        os.makedirs(SOUNDS_DIR)

    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    intents.voice_states = True 

    bot = discord.Client(intents=intents)

    async def regenerate_user_limit(uid):
        global user_limits, regeneration_trackers
        await asyncio.sleep(900)  
        user_limits[uid] = user_limits.get(uid, 0) + 17
        save_economy()
        regeneration_trackers.remove(uid)

    async def autonomous_chatter_loop():
        await bot.wait_until_ready()
        while not bot.is_closed():
            await asyncio.sleep(random.randint(1200, 2700))
            
            target_channel = bot.get_channel(TARGET_CHANNEL_ID)
            if target_channel:
                try:
                    recent_users = channel_active_users.get(target_channel.id, [])
                    if recent_users:
                        target_user = random.choice(recent_users)
                        auto_prompt = f"Say something out of nowhere. You can mention <@{target_user['id']}>."
                    else:
                        auto_prompt = "Say something completely out of nowhere to the chat."

                    async with target_channel.typing():
                        reply = ask_ai(OPENROUTER_API_KEY, auto_prompt, True, target_channel.id, autonomous=True)
                    
                    if reply and reply != "AI error 💀":
                        get_memory(target_channel.id).append(f"Bart (Autonomous): {reply}")
                        await target_channel.send(reply)
                except Exception as e:
                    print("Autonomous chatter failed:", e)

    async def join_and_play_audio(target_vc):
        try:
            vc_client = await target_vc.connect()
            start_time = time.time()
            while time.time() - start_time < 60 and vc_client.is_connected():
                sound_files = [f for f in os.listdir(SOUNDS_DIR) if f.endswith(('.mp3', '.wav'))]
                if sound_files:
                    sound_path = os.path.join(SOUNDS_DIR, random.choice(sound_files))
                    vc_client.play(discord.FFmpegPCMAudio(sound_path))
                    elapsed = 0
                    while vc_client.is_playing() and elapsed < 40:
                        await asyncio.sleep(1)
                        elapsed += 1
                else:
                    await asyncio.sleep(10)
                    break
                await asyncio.sleep(random.randint(10, 20))
            await vc_client.disconnect()
        except:
            if bot.voice_clients:
                for vc in bot.voice_clients:
                    try: await vc.disconnect()
                    except: pass

    async def voice_cycle_loop():
        await bot.wait_until_ready()
        while not bot.is_closed():
            await asyncio.sleep(300)
            target_vc = None
            if LAST_USER_VOICE_STATE and LAST_USER_VOICE_STATE.channel:
                target_vc = LAST_USER_VOICE_STATE.channel
            if not target_vc:
                for guild in bot.guilds:
                    for vc in guild.voice_channels:
                        if len(vc.members) > 0:
                            target_vc = vc
                            break
                    if target_vc: break
            if target_vc:
                await join_and_play_audio(target_vc)

    @bot.event
    async def on_ready():
        print(f"Logged in as {bot.user}")
        bot.loop.create_task(autonomous_chatter_loop())
        bot.loop.create_task(voice_cycle_loop())

    @bot.event
    async def on_message(message):
        global LAST_CHANNEL, activated_users, user_limits, regeneration_trackers, channel_active_users, LAST_USER_VOICE_STATE
        global active_trades, pending_takes, pending_gives

        if message.author.bot:
            return

        content = message.content.strip()
        uid = message.author.id
        content_lower = content.lower()

        if content in ["", ".", "..."]:
            return

        # ===================================================
        # COIN FLIP COMMAND
        # ===================================================
        if content_lower.startswith("!cf "):
            try:
                amount = int(content[4:].strip())
                if amount <= 0:
                    await message.reply("❌ Amount must be positive!")
                    return
                
                user_coins = get_coins(uid)
                max_flip = get_user_coinflip_limit(message.author)
                
                if amount > max_flip:
                    await message.reply(f"❌ Your role tier allows flipping up to **{max_flip}** coins (you tried {amount}).")
                    return
                
                if user_coins < amount:
                    await message.reply(f"❌ Not enough coins! You have **{user_coins}**, need **{amount}**.")
                    return
                
                initial_msg = await message.reply(f"🎰 Flipping **{amount}** coins...\n⏳ Rolling...")
                
                await asyncio.sleep(2)
                
                result = random.choice(["Heads", "Tails"])
                
                if result == "Heads":
                    add_coins(uid, amount)
                    emoji = "🏆"
                    status = "**WON**"
                    new_balance = get_coins(uid)
                    detail_msg = f"{emoji} {status}! You got **{amount}** coins!\n💰 New balance: **{new_balance}**"
                else:
                    add_coins(uid, -amount)
                    emoji = "💀"
                    status = "**LOST**"
                    new_balance = get_coins(uid)
                    detail_msg = f"{emoji} {status}! You lost **{amount}** coins.\n💰 New balance: **{new_balance}**"
                
                await initial_msg.edit(content=f"🎰 **{result}**\n{detail_msg}")
                
            except ValueError:
                await message.reply("⚠️ Usage: `!cf <number>` (e.g., `!cf 50`)")
                return

        # ===================================================
        # DM HANDLING (Trade responses)
        # ===================================================
        if isinstance(message.channel, discord.DMChannel):
            if content_lower in ["!agree", "!decline"]:
                target_id = message.author.id

                if target_id in active_trades:
                    trade_data = active_trades[target_id]
                    guild = bot.get_guild(trade_data["guild_id"])
                    origin_channel = bot.get_channel(trade_data["channel_id"])
                    
                    if not guild:
                        await message.reply("❌ Error: Server not found.")
                        return

                    initiator = guild.get_member(trade_data["initiator_id"])
                    target_member = guild.get_member(target_id)

                    if content_lower == "!decline":
                        await message.reply("🛑 You declined the trade.")
                        if initiator:
                            try:
                                await initiator.send(f"❌ **{target_member.display_name}** declined your trade.")
                            except: pass
                        del active_trades[target_id]
                        return

                    if not initiator or not target_member:
                        await message.reply("❌ Error: Trade data invalid.")
                        del active_trades[target_id]
                        return

                    try:
                        take_role_ids = trade_data.get("take_role_ids", [])
                        give_role_ids = trade_data.get("give_role_ids", [])
                        
                        for role_id in take_role_ids:
                            role = guild.get_role(role_id)
                            if role:
                                await target_member.remove_roles(role, reason="Trade executed.")
                                await initiator.add_roles(role, reason="Trade executed.")
                        
                        for role_id in give_role_ids:
                            role = guild.get_role(role_id)
                            if role:
                                await initiator.remove_roles(role, reason="Trade executed.")
                                await target_member.add_roles(role, reason="Trade executed.")

                        coin_amount = trade_data.get("coin_amount", 0)
                        if coin_amount > 0:
                            coin_direction = trade_data.get("coin_direction", "to_target")
                            if coin_direction == "to_target":
                                add_coins(target_id, coin_amount)
                                add_coins(trade_data["initiator_id"], -coin_amount)
                            else:
                                add_coins(trade_data["initiator_id"], coin_amount)
                                add_coins(target_id, -coin_amount)

                        take_role_names = trade_data.get("take_role_names", [])
                        give_role_names = trade_data.get("give_role_names", [])
                        
                        confirmation_msg = f"✅ Trade complete!"
                        if take_role_names:
                            confirmation_msg += f" You got **{', '.join(take_role_names)}**"
                        if coin_amount > 0:
                            if coin_direction == "to_target":
                                confirmation_msg += f" and **{coin_amount} Coins**"
                            confirmation_msg += "!"
                        else:
                            confirmation_msg += "!"
                        
                        await message.reply(confirmation_msg)
                        
                        try:
                            initiator_msg = f"🎉 Trade approved!"
                            if give_role_names:
                                initiator_msg += f" You got **{', '.join(give_role_names)}**"
                            if coin_amount > 0 and coin_direction == "to_initiator":
                                initiator_msg += f" and **{coin_amount} Coins**"
                            initiator_msg += "!"
                            await initiator.send(initiator_msg)
                        except: pass
                    
                    except discord.Forbidden:
                        await message.reply("❌ Permission Error: I can't modify roles.")
                    
                    del active_trades[target_id]
                else:
                    await message.reply("❌ No active trades.")
                return

            if content_lower.startswith("!set "):
                args = content[5:].strip().split()
                if len(args) < 2:
                    await message.reply("⚠️ Usage: `!set <type> <value>`")
                    return
                
                setting_type = args[0].lower()
                setting_value = " ".join(args[1:]).lower()
                
                if setting_type == "inventory":
                    if setting_value not in ["public", "anonymous", "hidden"]:
                        await message.reply("❌ Invalid setting.")
                        return
                    update_user_settings(uid, "inventory_visibility", setting_value)
                    await message.reply(f"✅ Inventory visibility set to **{setting_value}**!")
                    return
                
                elif setting_type == "trading":
                    if setting_value not in ["allowed", "disabled", "friends"]:
                        await message.reply("❌ Invalid setting.")
                        return
                    update_user_settings(uid, "trading_status", setting_value)
                    await message.reply(f"✅ Trading status set to **{setting_value}**!")
                    return
                
                elif setting_type == "hidename":
                    if setting_value not in ["on", "off"]:
                        await message.reply("❌ Invalid setting.")
                        return
                    hide_status = setting_value == "on"
                    update_user_settings(uid, "hide_name", hide_status)
                    await message.reply(f"✅ Name hiding **{setting_value}**!")
                    return
                
                elif setting_type == "hidenamebids":
                    if setting_value not in ["on", "off"]:
                        await message.reply("❌ Invalid setting.")
                        return
                    hide_bids_status = setting_value == "on"
                    update_user_settings(uid, "hidenamebids", hide_bids_status)
                    await message.reply(f"✅ Bid name hiding **{setting_value}**!")
                    return
                
                else:
                    await message.reply("❌ Unknown setting type.")
                    return
            
            return

        # ===================================================
        # SETTINGS COMMAND
        # ===================================================
        if content_lower == "!settings":
            settings_msg = (
                "⚙️ **YOUR SETTINGS** ⚙️\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                "`!set inventory <public|anonymous|hidden>`\n"
                "`!set trading <allowed|disabled|friends>`\n"
                "`!set hidename <on|off>`\n"
                "`!set hidenamebids <on|off>`"
            )
            try:
                await message.author.send(settings_msg)
                await message.reply("✅ Settings sent to your DMs!")
            except:
                await message.reply("❌ I can't send you DMs.")
            return

        if content_lower.startswith("!set "):
            args = content[5:].strip().split()
            if len(args) < 2:
                await message.reply("⚠️ Usage: `!set <type> <value>`")
                return
            
            setting_type = args[0].lower()
            setting_value = " ".join(args[1:]).lower()
            
            if setting_type == "inventory":
                if setting_value not in ["public", "anonymous", "hidden"]:
                    await message.reply("❌ Invalid setting.")
                    return
                update_user_settings(uid, "inventory_visibility", setting_value)
                await message.reply(f"✅ Inventory visibility set to **{setting_value}**!")
                return
            
            elif setting_type == "trading":
                if setting_value not in ["allowed", "disabled", "friends"]:
                    await message.reply("❌ Invalid setting.")
                    return
                update_user_settings(uid, "trading_status", setting_value)
                await message.reply(f"✅ Trading status set to **{setting_value}**!")
                return
            
            elif setting_type == "hidename":
                if setting_value not in ["on", "off"]:
                    await message.reply("❌ Invalid setting.")
                    return
                hide_status = setting_value == "on"
                update_user_settings(uid, "hide_name", hide_status)
                await message.reply(f"✅ Name hiding **{setting_value}**!")
                return
            
            elif setting_type == "hidenamebids":
                if setting_value not in ["on", "off"]:
                    await message.reply("❌ Invalid setting.")
                    return
                hide_bids_status = setting_value == "on"
                update_user_settings(uid, "hidenamebids", hide_bids_status)
                await message.reply(f"✅ Bid name hiding **{setting_value}**!")
                return
            
            else:
                await message.reply("❌ Unknown setting type.")
                return

        # ===================================================
        # INVENTORY VIEWER
        # ===================================================
        if content_lower.startswith("!inv "):
            if not message.mentions:
                await message.reply("⚠️ Usage: `!inv @user`")
                return
            
            target_member = message.mentions[0]
            target_uid = target_member.id
            
            target_settings = get_user_settings(target_uid)
            inventory_visibility = target_settings.get("inventory_visibility", "public")
            
            if inventory_visibility == "hidden":
                await message.reply(f"🔒 **{target_member.display_name}**'s inventory is hidden.")
                return
            
            inventory_text = f"📦 **{target_member.display_name}'s Tradeable Roles**\n━━━━━━━━━━━━━━━━━━━━━━\n"
            
            tradeable_roles_list = []
            
            for code, trade_info in tradeable_roles.items():
                role = message.guild.get_role(trade_info["role_id"])
                if role and role in target_member.roles:
                    if inventory_visibility == "anonymous":
                        role_str = f"• {trade_info['role_name']}"
                    else:
                        role_str = f"• **[{code}]** {trade_info['role_name']}"
                    tradeable_roles_list.append(role_str)
            
            if tradeable_roles_list:
                inventory_text += "\n".join(tradeable_roles_list)
            else:
                inventory_text += "**❌ No tradeable roles**"
            
            coins = get_coins(target_uid)
            limit = user_limits.get(target_uid, DEFAULT_LIMIT)
            inventory_text += f"\n\n**💰 Coins:** {coins}\n"
            inventory_text += f"**📉 Chat Limit:** {limit}"
            
            await message.reply(inventory_text)
            return

        # ===================================================
        # ABILITIES SHOP SYSTEM
        # ===================================================

        if content_lower == "!shop":
            if message.channel.id != ABILITIES_SHOP_CHANNEL_ID:
                await message.reply(f"❌ The abilities shop can only be accessed in <#{ABILITIES_SHOP_CHANNEL_ID}>")
                return
            
            await message.reply(
                "🛒 **BART'S MARKETPLACE** 🛒\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                "🔹 `!purchase limit` | **Cost: 50 Coins**\n"
                "   ↳ Extends your chat limit by +15 messages.\n\n"
                "🔹 `!purchase vc` | **Cost: 100 Coins**\n"
                "   ↳ Unlock the ability to command: `bart join the vc`.\n\n"
                "🔹 `!purchase stealth` | **Cost: 250 Coins**\n"
                "   ↳ Permanent immunity from limit checks!\n\n"
                "🔹 `!purchase friendship` | **Cost: 500 Coins**\n"
                "   ↳ Bart treats you as a close companion.\n\n"
                "🔹 `!purchase ultimate` | **Cost: 1000 Coins**\n"
                "   ↳ Boost your limit to 100 instantly.\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                "*Type the exact phrase to purchase!*"
            )
            return

        if content_lower.startswith("!purchase "):
            if message.channel.id != ABILITIES_SHOP_CHANNEL_ID:
                await message.reply(f"❌ The abilities shop can only be accessed in <#{ABILITIES_SHOP_CHANNEL_ID}>")
                return
            
            item = content_lower[10:].strip()
            coins = get_coins(uid)

            shop_catalog = {
                "limit": 50,
                "vc": 100,
                "stealth": 250,
                "friendship": 500,
                "ultimate": 1000
            }

            if item not in shop_catalog:
                await message.reply("💀 That item doesn't exist. Use `!shop`.")
                return

            cost = shop_catalog[item]
            if coins < cost:
                await message.reply(f"❌ Not enough coins! Need **{cost}**, you have **{coins}**.")
                return

            if item == "limit":
                user_limits[uid] = user_limits.get(uid, DEFAULT_LIMIT) + 15
                add_coins(uid, -cost)
                save_economy()
                await message.reply(f"✅ Spent {cost} Coins. Limit increased by +15!")
            
            elif item == "vc":
                if check_permission(uid, "vc_access"):
                    await message.reply("❌ You already have VC access!")
                    return
                grant_permission(uid, "vc_access", True)
                add_coins(uid, -cost)
                await message.reply(f"✅ Spent {cost} Coins. You can now command `bart join the vc`.")

            elif item == "stealth":
                if check_permission(uid, "stealth_pass"):
                    await message.reply("❌ You already have Stealth Pass!")
                    return
                grant_permission(uid, "stealth_pass", True)
                add_coins(uid, -cost)
                await message.reply(f"✅ Spent {cost} Coins! Your account now has zero limit drain.")

            elif item == "friendship":
                if check_permission(uid, "friendship"):
                    await message.reply("❌ We are already homies!")
                    return
                grant_permission(uid, "friendship", True)
                add_coins(uid, -cost)
                await message.reply(f"✅ Spent {cost} Coins. We are officially tight now.")

            elif item == "ultimate":
                user_limits[uid] = 100
                add_coins(uid, -cost)
                save_economy()
                await message.reply(f"✅ Spent {cost} Coins. Your limit is now **100**!")

            return

        # ===================================================
        # ROLE SHOP SYSTEM
        # ===================================================

        if content_lower == "!buyrole":
            if message.channel.id != ROLES_SHOP_CHANNEL_ID:
                await message.reply(f"❌ The roles shop can only be accessed in <#{ROLES_SHOP_CHANNEL_ID}>")
                return
            
            if not role_shop:
                await message.reply("❌ No roles available for purchase.")
                return

            roles_str = "\n".join([f"**[{code}]** {info['role_name']} - **{info['price']} Coins**" for code, info in sorted(role_shop.items())])
            await message.reply(
                f"🛍️ **AVAILABLE ROLES FOR PURCHASE**\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"{roles_str}\n\n"
                f"*Type `!buy <code>` to purchase a role*"
            )
            return

        if content_lower.startswith("!buy "):
            code = content[5:].strip()
            if code in role_shop:
                if message.channel.id != ROLES_SHOP_CHANNEL_ID:
                    await message.reply(f"❌ Role purchases can only be made in <#{ROLES_SHOP_CHANNEL_ID}>")
                    return
                
                role_info = role_shop[code]
                price = role_info["price"]
                role_id = role_info["role_id"]
                coins = get_coins(uid)

                if coins < price:
                    await message.reply(f"❌ Not enough coins! Need **{price}**, you have **{coins}**.")
                    return

                if uid not in user_inventory:
                    user_inventory[uid] = {}

                if code in user_inventory[uid]:
                    await message.reply(f"❌ You already own **{role_info['role_name']}**!")
                    return

                try:
                    member = message.guild.get_member(uid)
                    if not member:
                        await message.reply("❌ Error: Could not find you in the server.")
                        return

                    role = message.guild.get_role(role_id)
                    if not role:
                        await message.reply("❌ Error: Role not found in server.")
                        return

                    await member.add_roles(role, reason="Purchased from shop")
                    user_inventory[uid][code] = role_info.copy()
                    add_coins(uid, -price)
                    save_user_inventory()

                    await message.reply(f"✅ You purchased **{role_info['role_name']}** for **{price} Coins**!")
                except discord.Forbidden:
                    await message.reply("❌ Permission Error: I don't have permission to assign roles.")
                except Exception as e:
                    await message.reply(f"❌ Error: {str(e)}")
                return

        # ===================================================
        # SELLABLE ROLES SYSTEM
        # ===================================================

        if content_lower == "!sellroles":
            if message.channel.id != ROLES_SHOP_CHANNEL_ID:
                await message.reply(f"❌ Role selling can only be done in <#{ROLES_SHOP_CHANNEL_ID}>")
                return

            if uid not in user_inventory or not user_inventory[uid]:
                await message.reply("❌ Your inventory is empty.")
                return

            sellable_owned = []
            for code, info in user_inventory[uid].items():
                if code in sellable_roles:
                    sell_info = sellable_roles[code]
                    sellable_owned.append(f"**[{code}]** {info['role_name']} - Sell for: **{sell_info['sell_price']} Coins**")

            if not sellable_owned:
                await message.reply("❌ You have no sellable roles.")
                return

            roles_str = "\n".join(sellable_owned)
            await message.reply(
                f"💰 **YOUR SELLABLE ROLES**\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"{roles_str}\n\n"
                f"*Type `!sell <code>` to sell a role*"
            )
            return

        if content_lower.startswith("!sell "):
            if message.channel.id != ROLES_SHOP_CHANNEL_ID:
                await message.reply(f"❌ Role selling can only be done in <#{ROLES_SHOP_CHANNEL_ID}>")
                return

            code = content[6:].strip()
            
            if uid not in user_inventory or code not in user_inventory[uid]:
                await message.reply(f"❌ You don't own role `{code}`.")
                return

            if code not in sellable_roles:
                await message.reply(f"❌ Role `{code}` is not sellable.")
                return

            role_info = user_inventory[uid][code]
            sell_info = sellable_roles[code]
            sell_price = sell_info["sell_price"]

            try:
                member = message.guild.get_member(uid)
                role = message.guild.get_role(role_info["role_id"])
                if member and role:
                    await member.remove_roles(role, reason="Sold to shop")
            except:
                pass

            add_coins(uid, sell_price)
            del user_inventory[uid][code]
            save_user_inventory()

            await message.reply(f"✅ Sold **{role_info['role_name']}** for **{sell_price} Coins**!")
            return

        if content_lower == "!inventory":
            if uid not in user_inventory or not user_inventory[uid]:
                await message.reply("❌ Your inventory is empty.")
                return

            tradeable_roles_list = []
            sellable_roles_list = []

            for code, info in user_inventory[uid].items():
                role_str = f"**[{code}]** {info['role_name']}"
                if code in tradeable_roles:
                    tradeable_roles_list.append(role_str)
                if code in sellable_roles:
                    sell_price = sellable_roles[code]['sell_price']
                    sellable_roles_list.append(role_str + f" (Sell for: **{sell_price} Coins**)")

            inventory_text = "📦 **YOUR INVENTORY**\n━━━━━━━━━━━━━━━━━━━━━━\n"

            if tradeable_roles_list:
                inventory_text += f"**🔄 TRADEABLE ROLES:**\n" + "\n".join(tradeable_roles_list) + "\n\n"

            if sellable_roles_list:
                inventory_text += f"**💰 SELLABLE ROLES:**\n" + "\n".join(sellable_roles_list) + "\n"

            if not tradeable_roles_list and not sellable_roles_list:
                inventory_text += "No tradeable or sellable roles.\n"

            inventory_text += f"\n*Use `!trade @user`, `!sellroles`, `!sell <code>`*"
            await message.reply(inventory_text)
            return

        # ===================================================
        # TRADING SYSTEM
        # ===================================================

        if content_lower.startswith("!trade"):
            if message.channel.id != TRADE_CHANNEL_ID:
                await message.reply(f"❌ Trading can only be done in <#{TRADE_CHANNEL_ID}>")
                return
            
            if not message.mentions:
                await message.reply("⚠️ Usage: `!trade @user`")
                return
            
            target_member = message.mentions[0]
            if target_member.id == uid:
                await message.reply("💀 You cannot trade with yourself.")
                return
            if target_member.bot:
                await message.reply("❌ Bots cannot trade.")
                return

            target_settings = get_user_settings(target_member.id)
            target_trading_status = target_settings.get("trading_status", "allowed")
            
            if target_trading_status == "disabled":
                await message.reply(f"❌ **{target_member.display_name}** has trading disabled.")
                return

            target_tradeable_roles = []
            for code, trade_info in tradeable_roles.items():
                role = message.guild.get_role(trade_info["role_id"])
                if role and role in target_member.roles:
                    target_tradeable_roles.append((code, role, trade_info))

            if not target_tradeable_roles:
                await message.reply(f"❌ **{target_member.display_name}** has no tradeable roles.")
                return

            roles_list_str = "\n".join([f"• `{code}` - {info['role_name']}" for code, role, info in target_tradeable_roles])
            pending_takes[uid] = {"target_member": target_member, "guild": message.guild, "tradeable_roles": target_tradeable_roles}
            
            await message.reply(
                f"**Choose role(s) to take** from **{target_member.display_name}**:\n"
                f"{roles_list_str}\n\n"
                f"*Type `!take <code1> <code2> ...` to select multiple roles (space-separated).*"
            )
            return

        if content_lower.startswith("!take "):
            if uid not in pending_takes:
                await message.reply("❌ Run `!trade @user` first.")
                return

            code_queries = content[6:].strip().upper().split()
            trade_context = pending_takes[uid]
            target_member = trade_context["target_member"]
            guild = trade_context["guild"]
            tradeable_roles_list = trade_context["tradeable_roles"]

            matched_codes = []
            matched_roles = []
            matched_infos = []
            
            for code_query in code_queries:
                for code, role, info in tradeable_roles_list:
                    if code.upper() == code_query and code not in matched_codes:
                        matched_codes.append(code)
                        matched_roles.append(role)
                        matched_infos.append(info)
                        break

            if not matched_codes:
                await message.reply(f"❌ No valid role codes found.")
                return

            initiator_member = guild.get_member(uid)
            initiator_roles = [r for r in initiator_member.roles if not r.is_default()]
            if not initiator_roles:
                await message.reply("❌ You have no roles to offer back.")
                del pending_takes[uid]
                return

            my_tradeable_roles = []
            for code, trade_info in tradeable_roles.items():
                role = guild.get_role(trade_info["role_id"])
                if role and role in initiator_member.roles:
                    my_tradeable_roles.append((code, role, trade_info))

            if not my_tradeable_roles:
                await message.reply("❌ You have no tradeable roles.")
                del pending_takes[uid]
                return

            my_roles_str = "\n".join([f"• `{code}` - {info['role_name']}" for code, role, info in my_tradeable_roles])
            matched_info_str = ", ".join([f"`{info['role_name']}`" for info in matched_infos])
            
            pending_gives[uid] = {
                "target_member": target_member,
                "guild": guild,
                "take_roles": matched_roles,
                "take_codes": matched_codes,
                "take_infos": matched_infos,
                "my_tradeable_roles": my_tradeable_roles
            }
            del pending_takes[uid]

            await message.reply(
                f"🔒 Selected: **{matched_info_str}**.\n"
                f"**What will you give?** Pick one or more of your tradeable roles, and optionally coins:\n"
                f"{my_roles_str}\n\n"
                f"*Type `!give <code1> <code2> ... [+coins]` (e.g., `!give 001 002 +50` for roles + 50 coins).*"
            )
            return

        if content_lower.startswith("!give "):
            if uid not in pending_gives:
                await message.reply("❌ Run `!trade @user` first.")
                return

            give_input = content[6:].strip()
            context = pending_gives[uid]
            target_member = context["target_member"]
            guild = context["guild"]
            take_roles = context["take_roles"]
            take_codes = context["take_codes"]
            take_infos = context["take_infos"]
            my_tradeable_roles = context["my_tradeable_roles"]

            coin_amount = 0
            coin_direction = "to_target"
            code_queries = []
            parts = give_input.split()
            
            for part in parts:
                if part.startswith("+") or part.startswith("＋"):
                    try:
                        coin_amount = int(part[1:])
                    except:
                        pass
                else:
                    code_queries.append(part.upper())

            matched_give_codes = []
            matched_give_roles = []
            matched_give_infos = []
            
            for code_query in code_queries:
                for code, role, info in my_tradeable_roles:
                    if code.upper() == code_query and code not in matched_give_codes:
                        matched_give_codes.append(code)
                        matched_give_roles.append(role)
                        matched_give_infos.append(info)
                        break

            if not matched_give_codes and coin_amount == 0:
                await message.reply("❌ You must provide at least one role code or coins to trade.")
                return

            if coin_amount > 0:
                user_coins = get_coins(uid)
                if user_coins < coin_amount:
                    await message.reply(f"❌ Not enough coins! You have **{user_coins}** but trying to give **{coin_amount}**.")
                    return

            initiator_member = guild.get_member(uid)
            
            take_role_names = [info['role_name'] for info in take_infos]
            give_role_names = [info['role_name'] for info in matched_give_infos] if matched_give_infos else []
            
            initiator_settings = get_user_settings(uid)
            display_name = "Hidden Name" if initiator_settings.get("hide_name", False) else initiator_member.display_name
            
            active_trades[target_member.id] = {
                "initiator_id": uid,
                "channel_id": message.channel.id,
                "take_role_ids": [r.id for r in take_roles],
                "take_role_names": take_role_names,
                "give_role_ids": [r.id for r in matched_give_roles],
                "give_role_names": give_role_names,
                "guild_id": guild.id,
                "coin_amount": coin_amount,
                "coin_direction": coin_direction
            }
            del pending_gives[uid]

            trade_summary = f"📤 They will **TAKE**: {', '.join([f'`{name}`' for name in take_role_names])}\n"
            if give_role_names:
                trade_summary += f"📥 They will **GIVE**: {', '.join([f'`{name}`' for name in give_role_names])}\n"
            if coin_amount > 0:
                trade_summary += f"💰 They will **GIVE**: **＋{coin_amount} Coins**\n"

            try:
                await target_member.send(
                    f"🔔 **Incoming Role Trade Request!**\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"👤 **{display_name}** wants to trade with you.\n\n"
                    f"{trade_summary}"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"👉 *Type `!agree` to confirm, or `!decline` to cancel.*"
                )
                await message.reply(f"✅ Trade proposal sent to **{target_member.display_name}** via DM!")
            except discord.Forbidden:
                await message.reply(f"❌ Cannot send DM to **{target_member.display_name}**.")
                del active_trades[target_member.id]
            return

        # ===================================================
        # AUCTION SYSTEM
        # ===================================================
        
        if content_lower.startswith("!auctionreq "):
            if message.channel.id != AUCTION_CHANNEL_ID:
                await message.reply(f"❌ Auctions can only be started in <#{AUCTION_CHANNEL_ID}>")
                return
            
            code = content[12:].strip().upper()
            
            if code not in role_shop:
                await message.reply(f"❌ Role code `{code}` not found in shop.")
                return
            
            if code in active_auctions or any(a["role_code"] == code for a in auction_queue):
                await message.reply(f"❌ Auction already active or pending for `{code}`.")
                return
            
            auction_id = f"{code}_{uid}_{int(time.time())}"
            pending_auctions[auction_id] = {
                "initiator_uid": uid,
                "role_code": code,
                "bids": {},
                "timer_task": None,
                "start_time": time.time(),
                "starting_bid": 0
            }
            
            role_info = role_shop[code]
            min_bid = role_info["price"] + 200
            
            auction_queue.append({
                "auction_id": auction_id,
                "user_id": uid,
                "role_code": code,
                "role_name": role_info['role_name'],
                "min_bid": min_bid
            })
            
            await message.reply("✅ Your auction request has been sent to the devs for approval. Devs will see your auction in the approval channel!")
            
            # If this is the first auction in queue, process it
            if len(auction_queue) == 1:
                await process_next_auction(bot)
            return
        
        if content_lower.startswith("!bid "):
            if message.channel.id != AUCTION_PUBLIC_CHANNEL_ID:
                await message.reply(f"❌ Bids can only be placed in <#{AUCTION_PUBLIC_CHANNEL_ID}>")
                return
            
            await message.reply("❌ Use the button on the auction embed to place a bid!", ephemeral=True)
            return

        if content_lower in ["!balance", "!wallet", "!cash"]:
            coins = get_coins(uid)
            current_bal = user_limits.get(uid, DEFAULT_LIMIT)
            stealth_perk = "Active" if check_permission(uid, "stealth_pass") else "Inactive"
            await message.reply(
                f"💰 **{message.author.display_name}'s Profile**\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🪙 Bart Coins: **{coins}**\n"
                f"📉 Chat Limit Left: **{current_bal}**\n"
                f"🕶️ Stealth Pass: **{stealth_perk}**"
            )
            return

        # ===================================================
        # MAIN CHANNEL ONLY CHECK
        # ===================================================
        if message.channel.id != TARGET_CHANNEL_ID:
            return

        LAST_CHANNEL = message.channel
        if hasattr(message.author, 'voice'):
            LAST_USER_VOICE_STATE = message.author.voice

        if LAST_CHANNEL.id not in channel_active_users:
            channel_active_users[LAST_CHANNEL.id] = []
        user_info = {"id": uid, "name": message.author.display_name}
        if user_info not in channel_active_users[LAST_CHANNEL.id]:
            channel_active_users[LAST_CHANNEL.id].append(user_info)
            if len(channel_active_users[LAST_CHANNEL.id]) > 10:
                channel_active_users[LAST_CHANNEL.id].pop(0)

        add_coins(uid, random.randint(1, 5))

        if content_lower == "bart join the vc":
            if uid == 1507727597428146317 or check_permission(uid, "vc_access"):
                await message.reply("bet")
                async def delayed_vc_entry():
                    await asyncio.sleep(5)
                    if message.author.voice and message.author.voice.channel:
                        await join_and_play_audio(message.author.voice.channel)
                asyncio.create_task(delayed_vc_entry())
                return  
            else:
                await message.reply("❌ Access Denied. Buy VC access with `!purchase vc`.")
                return

        if (message.mentions or message.role_mentions) and "bart" not in content_lower:
            return

        if uid not in user_limits:
            user_limits[uid] = DEFAULT_LIMIT
            save_economy()

        if not check_permission(uid, "stealth_pass") and uid not in AUTHORIZED_USERS and user_limits[uid] <= 0:
            if uid not in regeneration_trackers:
                regeneration_trackers.add(uid)
                asyncio.create_task(regenerate_user_limit(uid))
            await message.reply("❌ Out of limits! Check `!balance` or buy more with `!shop`.")
            return  

        if uid not in activated_users:
            activated_users[uid] = False

        if not activated_users[uid]:
            if content_lower.startswith("bart"):
                activated_users[uid] = True
                prompt = content[4:].strip()
            else:
                return
        else:
            prompt = content[4:].strip() if content_lower.startswith("bart") else content

        replied_context = f"User ID: {uid} | "
        if message.reference:
            try:
                ref = await message.channel.fetch_message(message.reference.message_id)
                replied_context += f"\nReplying to {ref.author.display_name} (<@{ref.author.id}>): {ref.content}"
            except:
                pass

        full_prompt = f"{prompt}\n{replied_context}"

        async with message.channel.typing():
            reply = ask_ai(
                OPENROUTER_API_KEY,
                full_prompt,
                uid in AUTHORIZED_USERS,
                message.channel.id,
                uid=uid
            )

        if not reply:
            return

        if uid not in AUTHORIZED_USERS and not check_permission(uid, "stealth_pass"):
            user_limits[uid] -= 1
            save_economy()
            if user_limits[uid] <= 0 and uid not in regeneration_trackers:
                regeneration_trackers.add(uid)
                asyncio.create_task(regenerate_user_limit(uid))

        channel_mem = get_memory(message.channel.id)
        channel_mem.append(f"{message.author.display_name}: {prompt}")
        channel_mem.append(f"Bart: {reply}")

        await message.reply(reply)

    bot.run(DISCORD_TOKEN)

# =========================
# CONTROL
# =========================

def run_bot():
    global bot_thread, running
    if running: return
    running = True
    bot_thread = threading.Thread(target=lambda: start_bot())
    bot_thread.start()

def stop_bot():
    global bot, running
    running = False
    if bot:
        try: asyncio.run_coroutine_threadsafe(bot.close(), bot.loop)
        except: pass

# =========================
# GUI FUNCTIONS
# =========================

def set_mode(mode):
    global BOT_MODE
    BOT_MODE = mode
    messagebox.showinfo("Mode", mode)

def toggle_stealth():
    global STEALTH_MODE
    STEALTH_MODE = not STEALTH_MODE
    messagebox.showinfo("Stealth", str(STEALTH_MODE))

def instant_say():
    msg = simpledialog.askstring("Say", "What should Bart say?")
    if msg and LAST_CHANNEL:
        asyncio.run_coroutine_threadsafe(LAST_CHANNEL.send(msg), bot.loop)

def spam_message():
    msg = simpledialog.askstring("Spam", "Message?")
    count = simpledialog.askinteger("Spam", "How many?")
    if not msg or not count or not LAST_CHANNEL: return
    async def spam():
        for _ in range(count):
            await LAST_CHANNEL.send(msg)
            await asyncio.sleep(0.4)
    asyncio.run_coroutine_threadsafe(spam(), bot.loop)

def reset_memory():
    memory.clear()
    messagebox.showinfo("Memory", "Cleared")

def gui_add_limit():
    try:
        uid = int(limit_user_entry.get())
        amount = int(limit_amount_entry.get())
        user_limits[uid] = user_limits.get(uid, DEFAULT_LIMIT) + amount
        save_economy()
        messagebox.showinfo("Limit", f"User {uid}: {user_limits[uid]}")
    except: messagebox.showerror("Error", "Invalid inputs.")

def gui_wipe_limits():
    try:
        uid = int(limit_user_entry.get())
        if uid in user_limits:
            del user_limits[uid]
            save_economy()
            messagebox.showinfo("Success", f"Wiped limit for user {uid}.")
        else:
            messagebox.showerror("Error", f"User {uid} not found in limits.")
    except: messagebox.showerror("Error", "Invalid user ID.")

def gui_add_coins():
    try:
        uid = int(coin_user_entry.get())
        amount = int(coin_amount_entry.get())
        add_coins(uid, amount)
        messagebox.showinfo("Coins", f"User {uid}: {get_coins(uid)}")
    except: messagebox.showerror("Error", "Invalid inputs.")

def gui_wipe_economy():
    try:
        uid = int(coin_user_entry.get())
        if uid in user_wallets:
            del user_wallets[uid]
            if uid in user_permissions:
                del user_permissions[uid]
            save_economy()
            messagebox.showinfo("Success", f"Wiped coins for user {uid}.")
        else:
            messagebox.showerror("Error", f"User {uid} not found in wallets.")
    except: messagebox.showerror("Error", "Invalid user ID.")

def gui_update_personality():
    global BOT_PERSONALITY
    BOT_PERSONALITY = personality_text.get("1.0", tk.END).strip()
    if not BOT_PERSONALITY:
        BOT_PERSONALITY = "You are XBot. No AI assistant behavior."
    save_personality()
    messagebox.showinfo("Personality", "Updated!")

def gui_add_shop_role():
    try:
        code = shop_code_entry.get().strip()
        role_id_str = shop_role_id_entry.get().strip()
        role_name = shop_role_name_entry.get().strip()
        price_str = shop_price_entry.get().strip()
        
        if not all([code, role_id_str, role_name, price_str]):
            messagebox.showerror("Error", "All fields required.")
            return
        
        role_id = int(role_id_str)
        price = int(price_str)
        
        if code in role_shop:
            messagebox.showerror("Error", f"Code `{code}` exists.")
            return
        
        role_shop[code] = {
            "role_id": role_id,
            "role_name": role_name,
            "price": price
        }
        save_role_shop()
        
        shop_code_entry.delete(0, tk.END)
        shop_role_id_entry.delete(0, tk.END)
        shop_role_name_entry.delete(0, tk.END)
        shop_price_entry.delete(0, tk.END)
        
        refresh_shop_list()
        messagebox.showinfo("Success", f"Added `{code}`")
    except ValueError:
        messagebox.showerror("Error", "Invalid values.")

def gui_remove_shop_role():
    try:
        code = remove_shop_entry.get().strip()
        if code not in role_shop:
            messagebox.showerror("Error", f"Code `{code}` not found.")
            return
        
        del role_shop[code]
        save_role_shop()
        remove_shop_entry.delete(0, tk.END)
        refresh_shop_list()
        messagebox.showinfo("Success", f"Removed `{code}`")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def refresh_shop_list():
    shop_listbox.delete(0, tk.END)
    for code, info in sorted(role_shop.items()):
        shop_listbox.insert(tk.END, f"[{code}] {info['role_name']} - {info['price']}c")

def gui_add_tradeable_role():
    try:
        code = trade_code_entry.get().strip()
        role_id_str = trade_role_id_entry.get().strip()
        role_name = trade_role_name_entry.get().strip()
        
        if not all([code, role_id_str, role_name]):
            messagebox.showerror("Error", "All fields required.")
            return
        
        role_id = int(role_id_str)
        
        if code in tradeable_roles:
            messagebox.showerror("Error", f"Code `{code}` exists.")
            return
        
        tradeable_roles[code] = {
            "role_id": role_id,
            "role_name": role_name
        }
        save_tradeable_roles()
        
        trade_code_entry.delete(0, tk.END)
        trade_role_id_entry.delete(0, tk.END)
        trade_role_name_entry.delete(0, tk.END)
        
        refresh_tradeable_list()
        messagebox.showinfo("Success", f"Added tradeable role `{code}`")
    except ValueError:
        messagebox.showerror("Error", "Invalid values.")

def gui_remove_tradeable_role():
    try:
        code = remove_trade_entry.get().strip()
        if code not in tradeable_roles:
            messagebox.showerror("Error", f"Code `{code}` not found.")
            return
        
        del tradeable_roles[code]
        save_tradeable_roles()
        remove_trade_entry.delete(0, tk.END)
        refresh_tradeable_list()
        messagebox.showinfo("Success", f"Removed tradeable role `{code}`")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def refresh_tradeable_list():
    tradeable_listbox.delete(0, tk.END)
    for code, info in sorted(tradeable_roles.items()):
        tradeable_listbox.insert(tk.END, f"[{code}] {info['role_name']}")

def gui_add_sellable_role():
    try:
        code = sellable_code_entry.get().strip()
        role_id_str = sellable_role_id_entry.get().strip()
        role_name = sellable_role_name_entry.get().strip()
        sell_price_str = sellable_price_entry.get().strip()
        
        if not all([code, role_id_str, role_name, sell_price_str]):
            messagebox.showerror("Error", "All fields required.")
            return
        
        role_id = int(role_id_str)
        sell_price = int(sell_price_str)
        
        if code in sellable_roles:
            messagebox.showerror("Error", f"Code `{code}` exists.")
            return
        
        sellable_roles[code] = {
            "role_id": role_id,
            "role_name": role_name,
            "sell_price": sell_price
        }
        save_sellable_roles()
        
        sellable_code_entry.delete(0, tk.END)
        sellable_role_id_entry.delete(0, tk.END)
        sellable_role_name_entry.delete(0, tk.END)
        sellable_price_entry.delete(0, tk.END)
        
        refresh_sellable_list()
        messagebox.showinfo("Success", f"Added sellable role `{code}`")
    except ValueError:
        messagebox.showerror("Error", "Invalid values.")

def gui_remove_sellable_role():
    try:
        code = remove_sellable_entry.get().strip()
        if code not in sellable_roles:
            messagebox.showerror("Error", f"Code `{code}` not found.")
            return
        
        del sellable_roles[code]
        save_sellable_roles()
        remove_sellable_entry.delete(0, tk.END)
        refresh_sellable_list()
        messagebox.showinfo("Success", f"Removed sellable role `{code}`")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def refresh_sellable_list():
    sellable_listbox.delete(0, tk.END)
    for code, info in sorted(sellable_roles.items()):
        sellable_listbox.insert(tk.END, f"[{code}] {info['role_name']} - ${info['sell_price']}")

# Initialize GUI
root = tk.Tk()
root.title("XBot Dashboard")
root.geometry("600x800")

main_frame = tk.Frame(root)
main_frame.pack(fill="both", expand=True)

canvas = tk.Canvas(main_frame, highlightthickness=0)
scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

def _on_mousewheel(event):
    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
canvas.bind_all("<MouseWheel>", _on_mousewheel)

# Bot Config
setup_frame = tk.LabelFrame(scrollable_frame, text=" Bot Config ")
setup_frame.pack(fill="x", padx=8, pady=3)

tk.Label(setup_frame, text="Token:", font=("Arial", 8)).grid(row=0, column=0, sticky="w", padx=3, pady=1)
token_entry = tk.Entry(setup_frame, width=35, show="*", font=("Arial", 8))
token_entry.grid(row=0, column=1, padx=3, pady=1)

tk.Label(setup_frame, text="API Key:", font=("Arial", 8)).grid(row=1, column=0, sticky="w", padx=3, pady=1)
key_entry = tk.Entry(setup_frame, width=35, show="*", font=("Arial", 8))
key_entry.grid(row=1, column=1, padx=3, pady=1)

def start_clicked():
    global DISCORD_TOKEN, OPENROUTER_API_KEY
    DISCORD_TOKEN = token_entry.get().strip()
    OPENROUTER_API_KEY = key_entry.get().strip()
    if not DISCORD_TOKEN or not OPENROUTER_API_KEY:
        messagebox.showerror("Error", "Missing fields.")
        return
    run_bot()
    messagebox.showinfo("Bot", "Started.")

btn_frame = tk.Frame(setup_frame)
btn_frame.grid(row=2, column=0, columnspan=2, pady=2)
tk.Button(btn_frame, text="Start", bg="green", fg="white", width=10, font=("Arial", 8), command=start_clicked).pack(side="left", padx=2)
tk.Button(btn_frame, text="Stop", bg="red", fg="white", width=10, font=("Arial", 8), command=stop_bot).pack(side="left", padx=2)

# Modes
mode_frame = tk.LabelFrame(scrollable_frame, text=" Modes ")
mode_frame.pack(fill="x", padx=8, pady=3)
tk.Button(mode_frame, text="Normal", width=10, font=("Arial", 8), command=lambda: set_mode("normal")).pack(side="left", expand=True, padx=1)
tk.Button(mode_frame, text="Chill", width=10, font=("Arial", 8), command=lambda: set_mode("chill")).pack(side="left", expand=True, padx=1)
tk.Button(mode_frame, text="Aggressive", width=10, font=("Arial", 8), command=lambda: set_mode("aggressive")).pack(side="left", expand=True, padx=1)

# Management
mgmt_frame = tk.Frame(scrollable_frame)
mgmt_frame.pack(fill="x", padx=8, pady=3)

lim_lf = tk.LabelFrame(mgmt_frame, text=" Limits ")
lim_lf.pack(side="left", fill="both", expand=True, padx=1)

tk.Label(lim_lf, text="UID:", font=("Arial", 8)).pack(anchor="w", padx=2)
limit_user_entry = tk.Entry(lim_lf, width=12, font=("Arial", 8))
limit_user_entry.pack(padx=2, pady=1)

tk.Label(lim_lf, text="Amt:", font=("Arial", 8)).pack(anchor="w", padx=2)
limit_amount_entry = tk.Entry(lim_lf, width=12, font=("Arial", 8))
limit_amount_entry.pack(padx=2, pady=1)

tk.Button(lim_lf, text="Update", bg="gray", fg="white", font=("Arial", 7), command=gui_add_limit).pack(fill="x", padx=2, pady=1)
tk.Button(lim_lf, text="Wipe", bg="orange", font=("Arial", 7), command=gui_wipe_limits).pack(fill="x", padx=2, pady=1)

econ_lf = tk.LabelFrame(mgmt_frame, text=" Coins ")
econ_lf.pack(side="right", fill="both", expand=True, padx=1)

tk.Label(econ_lf, text="UID:", font=("Arial", 8)).pack(anchor="w", padx=2)
coin_user_entry = tk.Entry(econ_lf, width=12, font=("Arial", 8))
coin_user_entry.pack(padx=2, pady=1)

tk.Label(econ_lf, text="Amt:", font=("Arial", 8)).pack(anchor="w", padx=2)
coin_amount_entry = tk.Entry(econ_lf, width=12, font=("Arial", 8))
coin_amount_entry.pack(padx=2, pady=1)

tk.Button(econ_lf, text="Add/Remove", bg="gold", font=("Arial", 7), command=gui_add_coins).pack(fill="x", padx=2, pady=1)
tk.Button(econ_lf, text="Wipe", bg="darkred", fg="white", font=("Arial", 7), command=gui_wipe_economy).pack(fill="x", padx=2, pady=1)

# Personality
pers_frame = tk.LabelFrame(scrollable_frame, text=" Bot Personality ")
pers_frame.pack(fill="x", padx=8, pady=3)

personality_text = tk.Text(pers_frame, height=4, width=60, font=("Arial", 8))
personality_text.insert("1.0", BOT_PERSONALITY)
personality_text.pack(padx=2, pady=2)

tk.Button(pers_frame, text="Save Personality", bg="purple", fg="white", font=("Arial", 8), command=gui_update_personality).pack(fill="x", padx=2, pady=1)

# Role Shop
shop_frame = tk.LabelFrame(scrollable_frame, text=" Role Shop Manager ")
shop_frame.pack(fill="both", expand=True, padx=8, pady=3)

add_shop_frame = tk.LabelFrame(shop_frame, text=" Add Role ", font=("Arial", 8))
add_shop_frame.pack(fill="x", padx=2, pady=2)

tk.Label(add_shop_frame, text="Code:", font=("Arial", 8)).pack(anchor="w", padx=2)
shop_code_entry = tk.Entry(add_shop_frame, width=12, font=("Arial", 8))
shop_code_entry.pack(padx=2, pady=1)

tk.Label(add_shop_frame, text="Role ID:", font=("Arial", 8)).pack(anchor="w", padx=2)
shop_role_id_entry = tk.Entry(add_shop_frame, width=12, font=("Arial", 8))
shop_role_id_entry.pack(padx=2, pady=1)

tk.Label(add_shop_frame, text="Role Name:", font=("Arial", 8)).pack(anchor="w", padx=2)
shop_role_name_entry = tk.Entry(add_shop_frame, width=12, font=("Arial", 8))
shop_role_name_entry.pack(padx=2, pady=1)

tk.Label(add_shop_frame, text="Price:", font=("Arial", 8)).pack(anchor="w", padx=2)
shop_price_entry = tk.Entry(add_shop_frame, width=12, font=("Arial", 8))
shop_price_entry.pack(padx=2, pady=1)

tk.Button(add_shop_frame, text="Add", bg="lightgreen", font=("Arial", 8), command=gui_add_shop_role).pack(fill="x", padx=2, pady=1)

remove_shop_frame = tk.LabelFrame(shop_frame, text=" Remove ", font=("Arial", 8))
remove_shop_frame.pack(fill="x", padx=2, pady=2)

tk.Label(remove_shop_frame, text="Code:", font=("Arial", 8)).pack(anchor="w", padx=2)
remove_shop_entry = tk.Entry(remove_shop_frame, width=12, font=("Arial", 8))
remove_shop_entry.pack(padx=2, pady=1)

tk.Button(remove_shop_frame, text="Remove", bg="lightcoral", font=("Arial", 8), command=gui_remove_shop_role).pack(fill="x", padx=2, pady=1)

list_shop_frame = tk.LabelFrame(shop_frame, text=" Roles ", font=("Arial", 8))
list_shop_frame.pack(fill="both", expand=True, padx=2, pady=2)

shop_listbox = tk.Listbox(list_shop_frame, height=5, font=("Arial", 7))
shop_listbox.pack(fill="both", expand=True, padx=2, pady=2)

refresh_shop_list()

# Tradeable Roles
trade_frame = tk.LabelFrame(scrollable_frame, text=" Tradeable Roles Manager ")
trade_frame.pack(fill="both", expand=True, padx=8, pady=3)

add_trade_frame = tk.LabelFrame(trade_frame, text=" Add Role ", font=("Arial", 8))
add_trade_frame.pack(fill="x", padx=2, pady=2)

tk.Label(add_trade_frame, text="Code:", font=("Arial", 8)).pack(anchor="w", padx=2)
trade_code_entry = tk.Entry(add_trade_frame, width=12, font=("Arial", 8))
trade_code_entry.pack(padx=2, pady=1)

tk.Label(add_trade_frame, text="Role ID:", font=("Arial", 8)).pack(anchor="w", padx=2)
trade_role_id_entry = tk.Entry(add_trade_frame, width=12, font=("Arial", 8))
trade_role_id_entry.pack(padx=2, pady=1)

tk.Label(add_trade_frame, text="Role Name:", font=("Arial", 8)).pack(anchor="w", padx=2)
trade_role_name_entry = tk.Entry(add_trade_frame, width=12, font=("Arial", 8))
trade_role_name_entry.pack(padx=2, pady=1)

tk.Button(add_trade_frame, text="Add", bg="lightgreen", font=("Arial", 8), command=gui_add_tradeable_role).pack(fill="x", padx=2, pady=1)

remove_trade_frame = tk.LabelFrame(trade_frame, text=" Remove ", font=("Arial", 8))
remove_trade_frame.pack(fill="x", padx=2, pady=2)

tk.Label(remove_trade_frame, text="Code:", font=("Arial", 8)).pack(anchor="w", padx=2)
remove_trade_entry = tk.Entry(remove_trade_frame, width=12, font=("Arial", 8))
remove_trade_entry.pack(padx=2, pady=1)

tk.Button(remove_trade_frame, text="Remove", bg="lightcoral", font=("Arial", 8), command=gui_remove_tradeable_role).pack(fill="x", padx=2, pady=1)

list_trade_frame = tk.LabelFrame(trade_frame, text=" Tradeable Roles ", font=("Arial", 8))
list_trade_frame.pack(fill="both", expand=True, padx=2, pady=2)

tradeable_listbox = tk.Listbox(list_trade_frame, height=5, font=("Arial", 7))
tradeable_listbox.pack(fill="both", expand=True, padx=2, pady=2)

refresh_tradeable_list()

# Sellable Roles
sellable_frame = tk.LabelFrame(scrollable_frame, text=" Sellable Roles Manager ")
sellable_frame.pack(fill="both", expand=True, padx=8, pady=3)

add_sellable_frame = tk.LabelFrame(sellable_frame, text=" Add Role ", font=("Arial", 8))
add_sellable_frame.pack(fill="x", padx=2, pady=2)

tk.Label(add_sellable_frame, text="Code:", font=("Arial", 8)).pack(anchor="w", padx=2)
sellable_code_entry = tk.Entry(add_sellable_frame, width=12, font=("Arial", 8))
sellable_code_entry.pack(padx=2, pady=1)

tk.Label(add_sellable_frame, text="Role ID:", font=("Arial", 8)).pack(anchor="w", padx=2)
sellable_role_id_entry = tk.Entry(add_sellable_frame, width=12, font=("Arial", 8))
sellable_role_id_entry.pack(padx=2, pady=1)

tk.Label(add_sellable_frame, text="Role Name:", font=("Arial", 8)).pack(anchor="w", padx=2)
sellable_role_name_entry = tk.Entry(add_sellable_frame, width=12, font=("Arial", 8))
sellable_role_name_entry.pack(padx=2, pady=1)

tk.Label(add_sellable_frame, text="Sell Price:", font=("Arial", 8)).pack(anchor="w", padx=2)
sellable_price_entry = tk.Entry(add_sellable_frame, width=12, font=("Arial", 8))
sellable_price_entry.pack(padx=2, pady=1)

tk.Button(add_sellable_frame, text="Add", bg="lightgreen", font=("Arial", 8), command=gui_add_sellable_role).pack(fill="x", padx=2, pady=1)

remove_sellable_frame = tk.LabelFrame(sellable_frame, text=" Remove ", font=("Arial", 8))
remove_sellable_frame.pack(fill="x", padx=2, pady=2)

tk.Label(remove_sellable_frame, text="Code:", font=("Arial", 8)).pack(anchor="w", padx=2)
remove_sellable_entry = tk.Entry(remove_sellable_frame, width=12, font=("Arial", 8))
remove_sellable_entry.pack(padx=2, pady=1)

tk.Button(remove_sellable_frame, text="Remove", bg="lightcoral", font=("Arial", 8), command=gui_remove_sellable_role).pack(fill="x", padx=2, pady=1)

list_sellable_frame = tk.LabelFrame(sellable_frame, text=" Sellable Roles ", font=("Arial", 8))
list_sellable_frame.pack(fill="both", expand=True, padx=2, pady=2)

sellable_listbox = tk.Listbox(list_sellable_frame, height=5, font=("Arial", 7))
sellable_listbox.pack(fill="both", expand=True, padx=2, pady=2)

refresh_sellable_list()

# Utilities
util_frame = tk.LabelFrame(scrollable_frame, text=" Utils ")
util_frame.pack(fill="x", padx=8, pady=3)
tk.Button(util_frame, text="Say", width=8, font=("Arial", 8), command=instant_say).pack(side="left", expand=True, padx=1)
tk.Button(util_frame, text="Spam", width=8, font=("Arial", 8), command=spam_message).pack(side="left", expand=True, padx=1)
tk.Button(util_frame, text="Stealth", width=8, font=("Arial", 8), command=toggle_stealth).pack(side="left", expand=True, padx=1)
tk.Button(util_frame, text="Reset Mem", width=8, font=("Arial", 8), command=reset_memory).pack(side="left", expand=True, padx=1)

root.mainloop()