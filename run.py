import subprocess
import sys
import os
from src.utils.config_loader import load_settings

# Resolve CLI args + .env + prefixed envs (e.g., EU1_RCON_HOST)
_settings = load_settings()

# Backfill the *unprefixed* env vars so the rest of the app doesn't need changes.
# Any existing code that does os.getenv("RCON_HOST") etc. will now see the right values.
os.environ.update({
    "RCON_HOST": _settings.rcon_host,
    "RCON_PORT": str(_settings.rcon_port),
    "RCON_PASSWORD": _settings.rcon_password,
    "DISCORD_TOKEN": _settings.discord_token,
    "DISCORD_GUILD_ID": _settings.discord_guild_id,
    "DISCORD_ADMIN_CHANNEL_ID": _settings.discord_admin_channel_id,
    # DISCORD_ADMIN_ROLES is optional
    **({"DISCORD_ADMIN_ROLES": _settings.discord_admin_roles} if _settings.discord_admin_roles else {}),
    "CRCON_BASE_URL": _settings.crcon_base_url,
    "CRCON_API_TOKEN": _settings.crcon_api_token,
})

def main():
    try:
        # Change to src directory and run main.py
        os.chdir('src')
        result = subprocess.run([sys.executable, 'main.py'])
        return result.returncode
    except KeyboardInterrupt:
        print("\n✅ Bot stopped by user")
        return 0
    except Exception as e:
        print(f"\n❌ Error running bot: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
