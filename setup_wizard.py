import os
import sys
import shutil
from pathlib import Path
from dotenv import load_dotenv, set_key

def validate_key(key, provider):
    """Basic validation for API keys."""
    if not key:
        return False
    key = key.strip()
    if provider == "anthropic":
        return key.startswith("sk-ant-") and len(key) > 40
    if provider == "gemini":
        return len(key) > 30
    return True

def _is_headless() -> bool:
    """True on Linux/Pi without a display (i.e., not macOS or Windows)."""
    if sys.platform in ("win32", "darwin"):
        return False
    return "DISPLAY" not in os.environ

def setup_wizard():
    """Checks for API keys and prompts the user via GUI if they are missing.
    Skips silently on headless environments (e.g. Raspberry Pi / server)."""
    env_path = Path(".env")
    if not env_path.exists():
        env_path.touch()

    load_dotenv(env_path)

    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
    gemini_key = os.environ.get("GEMINI_API_KEY")

    if anthropic_key and gemini_key:
        return

    if _is_headless():
        if not anthropic_key:
            print("WARNING: ANTHROPIC_API_KEY not set. Please add it to your .env file.")
        return

    needs_anthropic = not anthropic_key
    needs_gemini = not gemini_key

    try:
        import tkinter as tk
        from tkinter import simpledialog, messagebox

        root = tk.Tk()
        root.title("DM Toolkit Setup")
        try:
            icon_path = Path(__file__).parent / "tools" / "DnDIcon-Computer.png"
            if icon_path.exists():
                root.iconphoto(True, tk.PhotoImage(file=str(icon_path)))
        except Exception:
            pass
        root.withdraw()

        if needs_anthropic:
            messagebox.showinfo("Setup Required", "The DM Toolkit needs an Anthropic API Key for core AI features (Claude).\n\nIf you don't have one, you can skip, but AI features will be disabled.")
            a_key = simpledialog.askstring("Anthropic API Key", "Paste your Anthropic API Key (sk-ant-...):", show='*')
            if a_key and validate_key(a_key, "anthropic"):
                set_key(str(env_path), "ANTHROPIC_API_KEY", a_key.strip())
                os.environ["ANTHROPIC_API_KEY"] = a_key.strip()
            elif a_key:
                messagebox.showwarning("Invalid Key", "The Anthropic key provided doesn't look valid. It should start with 'sk-ant-'.")

        if needs_gemini:
            prompt_gemini = messagebox.askyesno("Optional Setup", "Would you like to add a Gemini API Key? (Optional, used for free-tier generation and image analysis)")
            if prompt_gemini:
                g_key = simpledialog.askstring("Gemini API Key", "Paste your Gemini API Key:", show='*')
                if g_key and validate_key(g_key, "gemini"):
                    set_key(str(env_path), "GEMINI_API_KEY", g_key.strip())
                    os.environ["GEMINI_API_KEY"] = g_key.strip()
                elif g_key:
                    messagebox.showwarning("Invalid Key", "The Gemini key provided seems too short to be valid.")

        # Migration from a previous install
        want_migrate = messagebox.askyesno(
            "Import Previous Data",
            "Do you have a previous DM Toolkit installation?\n\n"
            "If so, your campaign notes, NPCs, and lore files can be imported automatically."
        )
        if want_migrate:
            _migrate_from_previous(root, env_path)

        root.destroy()
    except Exception as e:
        print(f"Could not open setup window: {e}")
        print("Please create a .env file manually with ANTHROPIC_API_KEY=your_key")


def _migrate_from_previous(root, current_env_path):
    """Copy campaign data (and optionally .env) from a previous install folder."""
    from tkinter import filedialog, messagebox

    prev_dir = filedialog.askdirectory(
        parent=root,
        title="Select your previous DM Toolkit folder"
    )
    if not prev_dir:
        return

    prev = Path(prev_dir)

    # Sanity check — make sure it looks like a DM Toolkit install
    if not (prev / "server.py").exists() or not (prev / "campaign").exists():
        messagebox.showwarning(
            "Not Recognised",
            "That folder doesn't look like a DM Toolkit installation.\n"
            "Please select the folder that contains server.py and the campaign folder."
        )
        return

    current_campaign = Path("campaign")
    prev_campaign = prev / "campaign"
    imported = []
    skipped = []

    for item in prev_campaign.iterdir():
        if not item.is_dir():
            continue
        dest = current_campaign / item.name
        if dest.exists():
            skipped.append(item.name)
        else:
            shutil.copytree(item, dest)
            imported.append(item.name)

    # Offer to copy API keys from the previous install
    prev_env = prev / ".env"
    if prev_env.exists():
        load_dotenv(prev_env)
        prev_has_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
        load_dotenv(current_env_path, override=True)
        current_has_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
        if prev_has_key and not current_has_key:
            copy_keys = messagebox.askyesno(
                "Import API Keys",
                "The previous installation has API keys saved.\n\n"
                "Copy them to the new installation?"
            )
            if copy_keys:
                shutil.copy2(prev_env, current_env_path)
                load_dotenv(current_env_path, override=True)

    lines = []
    if imported:
        lines.append(f"Imported: {', '.join(imported)}")
    if skipped:
        lines.append(f"Already present (skipped): {', '.join(skipped)}")
    if not imported and not skipped:
        lines.append("No campaign folders found in the previous install.")

    messagebox.showinfo("Import Complete", "\n".join(lines))

if __name__ == "__main__":
    setup_wizard()
