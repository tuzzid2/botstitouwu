import os
import json
import random
import web.py
from datetime import datetime, timezone

import discord
from discord.ext import commands

# ============================================================
#  CONFIGURACIÓN
# ============================================================

PREFIX = "."
DATA_FILE = "vouches.json"
ACCENT_COLOR = 0x8E7CFF  # color estilo "nekotina" (morado/violeta)
ERROR_COLOR = 0xFF4C4C
SUCCESS_COLOR = 0x57F287

# REEMPLAZA AQUÍ CON EL NOMBRE O ID DEL ROL AUTORIZADO
ROL_AUTORIZADO = "💲  . Buyer ༄.°" 

# Tu Token de Discord obtenido del portal de desarrolladores
TOKEN = "MTUzMjg0MzM3MjUwMTI3MDY2OQ.GGWN1z.UvoMSNKqtZ93xUhNB0f1-9uMrnnkLyYInys5Rw"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)


# ============================================================
#  MANEJO DE DATOS (persistencia en JSON)
# ============================================================

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def get_guild_data(data, guild_id):
    gid = str(guild_id)
    if gid not in data:
        data[gid] = {"total": 0, "users": {}}
    return data[gid]


# ============================================================
#  EVENTOS Y VERIFICADORES CUSTOM
# ============================================================

def tiene_rol_o_admin():
    """Check que permite ejecutar si el usuario es Admin o posee el rol configurado."""
    async def predicate(ctx):
        # 1. Si es Administrador del servidor, pasa directo
        if ctx.author.guild_permissions.administrator:
            return True
        
        # 2. Si tiene el rol por nombre o ID, pasa
        for role in ctx.author.roles:
            if role.name == ROL_AUTORIZADO or str(role.id) == str(ROL_AUTORIZADO):
                return True
                
        # Si no cumple ninguna condición, lanza error de rol faltante
        raise commands.MissingRole(ROL_AUTORIZADO)
    return commands.check(predicate)


@bot.event
async def on_ready():
    print(f"✅ Conectado como {bot.user} (ID: {bot.user.id})")
    await bot.change_presence(
        activity=discord.Game(name=f"{PREFIX}help | by Dylan")
    )


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return  # ignoramos comandos que no existen

    if isinstance(error, commands.MissingRole):
        msg = f"❌ No tienes el rol requerido (`{ROL_AUTORIZADO}`) ni permisos de Administrador para usar este comando."
    elif isinstance(error, commands.MissingRequiredArgument):
        msg = f"Te faltó un argumento: `{error.param.name}`."
    elif isinstance(error, commands.MissingPermissions):
        msg = "No tienes permisos suficientes para usar este comando."
    elif isinstance(error, commands.BotMissingPermissions):
        msg = "Me faltan permisos para ejecutar este comando."
    elif isinstance(error, commands.MemberNotFound):
        msg = "No encontré a ese usuario."
    elif isinstance(error, commands.BadArgument):
        msg = "Uno de los argumentos que diste no es válido."
    else:
        msg = f"Ocurrió un error: `{error}`"
        print(f"[ERROR] {error}")

    embed = discord.Embed(title="❌ Error", description=msg, color=ERROR_COLOR)
    await ctx.send(embed=embed)


# ============================================================
#  COMANDO: HELP
# ============================================================

@bot.command(name="help")
async def help_command(ctx):
    embed = discord.Embed(
        title="📖 Lista de comandos",
        description=f"Prefijo actual: `{PREFIX}`",
        color=ACCENT_COLOR,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_thumbnail(url=bot.user.display_avatar.url)

    embed.add_field(
        name="⚙️ General",
        value=(
            f"`{PREFIX}ping` — Muestra la latencia del bot\n"
            f"`{PREFIX}userinfo [@user]` — Info de un usuario\n"
            f"`{PREFIX}serverinfo` — Info del servidor\n"
            f"`{PREFIX}avatar [@user]` — Muestra el avatar de alguien"
        ),
        inline=False,
    )
    embed.add_field(
        name="🎉 Diversión",
        value=(
            f"`{PREFIX}say <texto>` — El bot repite tu mensaje\n"
            f"`{PREFIX}8ball <pregunta>` — Bola 8 mágica"
        ),
        inline=False,
    )
    embed.add_field(
        name="✅ Vouch",
        value=(
            f"`{PREFIX}vouch [@user] [razón]` — Da un vouch (sube el contador)\n"
            f"`{PREFIX}vouches [@user]` — Revisa cuántos vouches tiene alguien\n"
            f"`{PREFIX}topvouches` — Top 10 usuarios con más vouches"
        ),
        inline=False,
    )
    embed.add_field(
        name="🛠️ Moderación",
        value=f"`{PREFIX}clear <cantidad>` — Borra mensajes (requiere permisos)",
        inline=False,
    )
    embed.set_footer(text=f"Solicitado por {ctx.author}", icon_url=ctx.author.display_avatar.url)
    await ctx.send(embed=embed)


# ============================================================
#  COMANDO: PING
# ============================================================

@bot.command(name="ping")
async def ping(ctx):
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Latencia: **{latency}ms**",
        color=ACCENT_COLOR,
    )
    await ctx.send(embed=embed)


# ============================================================
#  COMANDO: USERINFO
# ============================================================

@bot.command(name="userinfo")
async def userinfo(ctx, member: discord.Member = None):
    member = member or ctx.author

    roles = [role.mention for role in member.roles if role.name != "@everyone"]
    roles_str = ", ".join(roles) if roles else "Sin roles"

    embed = discord.Embed(title=f"👤 Información de {member}", color=ACCENT_COLOR)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Apodo", value=member.display_name, inline=True)
    embed.add_field(name="Bot", value="Sí" if member.bot else "No", inline=True)
    embed.add_field(
        name="Cuenta creada",
        value=discord.utils.format_dt(member.created_at, style="R"),
        inline=True,
    )
    if member.joined_at:
        embed.add_field(
            name="Se unió al servidor",
            value=discord.utils.format_dt(member.joined_at, style="R"),
            inline=True,
        )
    embed.add_field(name=f"Roles [{len(roles)}]", value=roles_str, inline=False)
    await ctx.send(embed=embed)


# ============================================================
#  COMANDO: SERVERINFO
# ============================================================

@bot.command(name="serverinfo")
async def serverinfo(ctx):
    guild = ctx.guild
    embed = discord.Embed(title=f"🏠 {guild.name}", color=ACCENT_COLOR)
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="Dueño", value=str(guild.owner), inline=True)
    embed.add_field(name="Miembros", value=guild.member_count, inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    embed.add_field(name="Canales de texto", value=len(guild.text_channels), inline=True)
    embed.add_field(name="Canales de voz", value=len(guild.voice_channels), inline=True)
    embed.add_field(
        name="Creado",
        value=discord.utils.format_dt(guild.created_at, style="R"),
        inline=True,
    )
    embed.set_footer(text=f"ID: {guild.id}")
    await ctx.send(embed=embed)


# ============================================================
#  COMANDO: AVATAR
# ============================================================

@bot.command(name="avatar")
async def avatar(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"🖼️ Avatar de {member}", color=ACCENT_COLOR)
    embed.set_image(url=member.display_avatar.url)
    await ctx.send(embed=embed)


# ============================================================
#  COMANDO: SAY
# ============================================================

@bot.command(name="say")
async def say(ctx, *, texto: str):
    try:
        await ctx.message.delete()
    except discord.Forbidden:
        pass
    await ctx.send(texto)


# ============================================================
#  COMANDO: 8BALL
# ============================================================

RESPUESTAS_8BALL = [
    "Sí, definitivamente.", "No cuentes con ello.", "Es cierto.",
    "Muy dudoso.", "Pregúntame más tarde.", "Sin duda alguna.",
    "No lo creo.", "Las señales apuntan a que sí.", "Concéntrate y pregunta otra vez."
]

@bot.command(name="8ball")
async def eight_ball(ctx, *, pregunta: str):
    respuesta = random.choice(RESPUESTAS_8BALL)
    embed = discord.Embed(title="🔮 Bola 8 Mágica", color=ACCENT_COLOR)
    embed.add_field(name="Pregunta:", value=pregunta, inline=False)
    embed.add_field(name="Respuesta:", value=respuesta, inline=False)
    await ctx.send(embed=embed)


# ============================================================
#  SISTEMA DE VOUCHES (Con filtro de Rol o Admin)
# ============================================================

@bot.command(name="vouch")
@tiene_rol_o_admin()  # Solo los usuarios con el Rol o con Permisos de Administrador pueden usarlo
async def vouch(ctx, member: discord.Member, *, razon: str = "Sin razón especificada"):
    if member.id == ctx.author.id:
        embed = discord.Embed(title="❌ Error", description="No puedes darte un vouch a ti mismo.", color=ERROR_COLOR)
        return await ctx.send(embed=embed)

    if member.bot:
        embed = discord.Embed(title="❌ Error", description="No puedes darle un vouch a unbot.", color=ERROR_COLOR)

    data = load_data()
    guild_data = get_guild_data(data, ctx.guild.id)
    
    uid = str(member.id)
    if uid not in guild_data["users"]:
        guild_data["users"][uid] = {"count": 0, "history": []}
        
    guild_data["users"][uid]["count"] += 1
    guild_data["total"] += 1
    
    guild_data["users"][uid]["history"].append({
        "by": ctx.author.id,
        "razon": razon,
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    })
    save_data(data)
    
    embed = discord.Embed(
        title="✅ Vouch Registrado", 
        description=f"¡{ctx.author.mention} le ha otorgado un vouch a {member.mention}!", 
        color=SUCCESS_COLOR
    )
    embed.add_field(name="Razón:", value=razon, inline=False)
    embed.add_field(name="Total de vouches de este usuario:", value=f"`{guild_data['users'][uid]['count']}`", inline=True)
    await ctx.send(embed=embed)


@bot.command(name="vouches")
async def vouches(ctx, member: discord.Member = None):
    member = member or ctx.author
    data = load_data()
    guild_data = get_guild_data(data, ctx.guild.id)
    
    uid = str(member.id)
    count = guild_data["users"].get(uid, {}).get("count", 0)
    
    embed = discord.Embed(
        title=f"📊 Reputación de {member.display_name}", 
        description=f"Este usuario cuenta con **{count}** vouches en este servidor.", 
        color=ACCENT_COLOR
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    await ctx.send(embed=embed)


@bot.command(name="topvouches")
async def topvouches(ctx):
    data = load_data()
    guild_data = get_guild_data(data, ctx.guild.id)
    users = guild_data.get("users", {})
    
    sorted_users = sorted(users.items(), key=lambda item: item["count"], reverse=True)[:10]
    
    if not sorted_users:
        embed = discord.Embed(title="🏆 Top 10 Vouches", description="No hay registros de vouches en este servidor aún.", color=ACCENT_COLOR)
        return await ctx.send(embed=embed)
        
    description = ""
    for index, (uid, udata) in enumerate(sorted_users, start=1):
        count = udata["count"]
        description += f"**#{index}** <@{uid}> — `{count}` vouches\n"
        
    embed = discord.Embed(
        title="🏆 Top 10 Reputación del Servidor", 
        description=description, 
        color=ACCENT_COLOR,
        timestamp=datetime.now(timezone.utc)
    )
    await ctx.send(embed=embed)


# ============================================================
#  COMANDO: CLEAR (Moderación)
# ============================================================

@bot.command(name="clear")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, cantidad: int):
    if cantidad < 1:
        embed = discord.Embed(title="❌ Error", description="Debes borrar al menos 1 mensaje.", color=ERROR_COLOR)
        return await ctx.send(embed=embed)
    
    await ctx.channel.purge(limit=cantidad + 1)
    embed = discord.Embed(description=f"🧹 Se eliminaron `{cantidad}` mensajes.", color=SUCCESS_COLOR)
    await ctx.send(embed=embed, delete_after=3)


# Ejecución del bot
bot.run(TOKEN)
