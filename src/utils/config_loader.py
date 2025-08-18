from __future__ import annotations
import os
import argparse
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

@dataclass(frozen=True)
class Settings:
    # RCON
    rcon_host: str
    rcon_port: int
    rcon_password: str
    # Discord
    discord_token: str
    discord_guild_id: str
    discord_admin_channel_id: str
    discord_admin_roles: Optional[str]  # comma-separated
    # CRCON
    crcon_base_url: str
    crcon_api_token: str

def _env_get(prefix: str, key: str, default: Optional[str] = None) -> Optional[str]:
    # Prefer PREFIXED var, then unprefixed, then default
    return os.getenv(f"{prefix}{key}", os.getenv(key, default))

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="HLL Admin Responder (env-prefix enabled)")
    p.add_argument("--env-prefix", default="", help="Env var prefix, e.g. S1_")
    p.add_argument("--config-file", default=None, help="Path to .env (optional)")

    # Optional direct overrides (take precedence over env)
    p.add_argument("--rcon-host")
    p.add_argument("--rcon-port", type=int)
    p.add_argument("--rcon-password")
    p.add_argument("--discord-token")
    p.add_argument("--discord-guild-id")
    p.add_argument("--discord-admin-channel-id")
    p.add_argument("--discord-admin-roles")
    p.add_argument("--crcon-base-url")
    p.add_argument("--crcon-api-token")
    return p.parse_args()

def load_settings() -> Settings:
    args = parse_args()
    load_dotenv(dotenv_path=args.config_file, override=False)
    P = args.env_prefix

    rcon_host     = args.rcon_host     or _env_get(P, "RCON_HOST")
    rcon_port_raw = args.rcon_port     or _env_get(P, "RCON_PORT")
    rcon_port     = int(rcon_port_raw) if rcon_port_raw is not None else None
    rcon_password = args.rcon_password or _env_get(P, "RCON_PASSWORD")

    discord_token            = args.discord_token            or _env_get(P, "DISCORD_TOKEN")
    discord_guild_id         = args.discord_guild_id         or _env_get(P, "DISCORD_GUILD_ID")
    discord_admin_channel_id = args.discord_admin_channel_id or _env_get(P, "DISCORD_ADMIN_CHANNEL_ID")
    discord_admin_roles      = args.discord_admin_roles      or _env_get(P, "DISCORD_ADMIN_ROLES")

    crcon_base_url  = args.crcon_base_url  or _env_get(P, "CRCON_BASE_URL")
    crcon_api_token = args.crcon_api_token or _env_get(P, "CRCON_API_TOKEN")

    missing = [k for k, v in {
        "RCON_HOST": rcon_host,
        "RCON_PORT": rcon_port,
        "RCON_PASSWORD": rcon_password,
        "DISCORD_TOKEN": discord_token,
        "DISCORD_GUILD_ID": discord_guild_id,
        "DISCORD_ADMIN_CHANNEL_ID": discord_admin_channel_id,
        "CRCON_BASE_URL": crcon_base_url,
        "CRCON_API_TOKEN": crcon_api_token,
    }.items() if v in (None, "")]
    if missing:
        raise SystemExit(
            "Missing required config keys: " + ", ".join(missing) +
            " (tip: add --env-prefix like S1_ and/or fill your .env)"
        )

    return Settings(
        rcon_host=rcon_host,
        rcon_port=rcon_port,
        rcon_password=rcon_password,
        discord_token=discord_token,
        discord_guild_id=discord_guild_id,
        discord_admin_channel_id=discord_admin_channel_id,
        discord_admin_roles=discord_admin_roles,
        crcon_base_url=crcon_base_url,
        crcon_api_token=crcon_api_token,
    )
