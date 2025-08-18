from src.utils.config_loader import Settings
from dotenv import dotenv_values, load_dotenv
import os
import sys
from collections import defaultdict
import argparse

REQUIRED_KEYS = [
    "RCON_HOST", "RCON_PORT", "RCON_PASSWORD",
    "DISCORD_TOKEN", "DISCORD_GUILD_ID", "DISCORD_ADMIN_CHANNEL_ID",
    "CRCON_BASE_URL", "CRCON_API_TOKEN"
]

def parse_args():
    p = argparse.ArgumentParser(description="Check multi-server config file")
    p.add_argument("--env-prefix", action="append", help="Env var prefix, e.g. S1_ (repeatable)")
    p.add_argument("--config-file", default=".env", help="Path to .env file")
    return p.parse_args()

def _env_get(prefix: str, key: str, default=None):
    return os.getenv(f"{prefix}{key}", os.getenv(key, default))

def resolve_settings_for_prefix(prefix: str, file_path: str) -> Settings:
    def val(k): return _env_get(prefix, k)

    missing = [k for k in REQUIRED_KEYS if not val(k)]
    if missing:
        raise ValueError(f"Prefix {prefix}: missing keys: {', '.join(missing)}")

    return Settings(
        rcon_host=val("RCON_HOST"),
        rcon_port=int(val("RCON_PORT")),
        rcon_password=val("RCON_PASSWORD"),
        discord_token=val("DISCORD_TOKEN"),
        discord_guild_id=val("DISCORD_GUILD_ID"),
        discord_admin_channel_id=val("DISCORD_ADMIN_CHANNEL_ID"),
        discord_admin_roles=val("DISCORD_ADMIN_ROLES"),
        crcon_base_url=val("CRCON_BASE_URL"),
        crcon_api_token=val("CRCON_API_TOKEN")
    )

def find_prefixes(dotenv_path=".env"):
    values = dotenv_values(dotenv_path)
    prefixes = set()
    for key in values:
        if "_" in key:
            maybe_prefix, rest = key.split("_", 1)
            if rest in REQUIRED_KEYS or rest.startswith("DISCORD_"):
                prefixes.add(maybe_prefix + "_")
    return sorted(prefixes)

def print_config(prefix: str, settings: Settings):
    label = "(default)" if prefix == "" else prefix
    print(f"\n[Prefix: {label}]")
    print(f"  RCON_HOST={settings.rcon_host}")
    print(f"  RCON_PORT={settings.rcon_port}")
    print(f"  RCON_PASSWORD={'***' if settings.rcon_password else ''}")
    print(f"  DISCORD_TOKEN={'***' if settings.discord_token else ''}")
    print(f"  DISCORD_GUILD_ID={settings.discord_guild_id}")
    print(f"  DISCORD_ADMIN_CHANNEL_ID={settings.discord_admin_channel_id}")
    print(f"  DISCORD_ADMIN_ROLES={settings.discord_admin_roles}")
    print(f"  CRCON_BASE_URL={settings.crcon_base_url}")
    print(f"  CRCON_API_TOKEN={'***' if settings.crcon_api_token else ''}")

def check_cross_conflicts(configs: dict):
    combos = defaultdict(list)

    for prefix, settings in configs.items():
        key = (settings.discord_token, settings.discord_admin_channel_id)
        combos[key].append(prefix)

    for (token, channel_id), shared_by in combos.items():
        if len(shared_by) > 1:
            print(
                f"\nWARNING: The following prefixes share the same DISCORD_TOKEN + DISCORD_ADMIN_CHANNEL_ID:\n  "
                + ", ".join(shared_by)
            )
            print("This may result in message routing conflicts. Consider assigning unique forum channels per server.\n")

def check_crcon_conflicts(configs: dict):
    crcon_urls = defaultdict(list)

    for prefix, settings in configs.items():
        crcon_urls[settings.crcon_base_url].append(prefix)

    for url, shared_by in crcon_urls.items():
        if len(shared_by) > 1:
            print(
                f"\nWARNING: The following prefixes share the same CRCON_BASE_URL ({url}):\n  "
                + ", ".join(shared_by)
            )
            print("This will result in multiple instances listening to the same CRCON log stream.\n"
                  "You must assign a unique CRCON_BASE_URL per server config.\n")

def main():
    args = parse_args()

    load_dotenv(dotenv_path=args.config_file or ".env", override=False)

    if args.env_prefix:
        prefixes = args.env_prefix
    else:
        prefixes = [""] + find_prefixes(args.config_file or ".env")

    if not prefixes:
        print("No prefixes found or specified.")
        sys.exit(1)

    print(f"Checking {len(prefixes)} config{'s' if len(prefixes) > 1 else ''} from {args.config_file or '.env'}...")
    configs = {}

    for prefix in prefixes:
        try:
            settings = resolve_settings_for_prefix(prefix, args.config_file or ".env")
            print_config(prefix, settings)
            configs[prefix] = settings
        except Exception as e:
            print(f"\nERROR: {e}")
            continue

    check_cross_conflicts(configs)
    check_crcon_conflicts(configs)

if __name__ == "__main__":
    main()
