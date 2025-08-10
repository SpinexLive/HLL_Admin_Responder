from src.config_loader import load_settings

def main():
    s = load_settings()
    print("Resolved configuration:")
    print(f"  RCON_HOST={s.rcon_host}")
    print(f"  RCON_PORT={s.rcon_port}")
    print(f"  RCON_PASSWORD={'***' if s.rcon_password else ''}")
    print(f"  DISCORD_TOKEN={'***' if s.discord_token else ''}")
    print(f"  DISCORD_GUILD_ID={s.discord_guild_id}")
    print(f"  DISCORD_ADMIN_CHANNEL_ID={s.discord_admin_channel_id}")
    print(f"  DISCORD_ADMIN_ROLES={s.discord_admin_roles}")
    print(f"  CRCON_BASE_URL={s.crcon_base_url}")
    print(f"  CRCON_API_TOKEN={'***' if s.crcon_api_token else ''}")

if __name__ == "__main__":
    main()
