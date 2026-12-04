# Planning New Features for dm_toolkit.html

1. I found the list at /design/RandomEnounter.txt. I think this kind of thing is really fun. We should have this kind of thing added to our project. We should review the list to see if we have any improvements to it. We should also research and think if there are any other type of "random tables" that might be fun to add to the tool. 

Status: COMPLETED

2. New Sounds for Ambiance:

  1. Missing Atmospheric Loops (The "Bed")
  These should be seamless loops (usually .mp3 to save space). Look for files at least 30–60 seconds long that don't have a jarring start or end.

   * rain_loop.mp3: Steady, medium rain. Avoid "thunder" in this file since you have a separate thunder button.
   * wind_howl.mp3: Low-frequency whistling wind. Great for mountains or abandoned ruins.
   * forest_birds.mp3: Soft, ambient chirping. Look for "temperate forest" rather than "jungle" for general fantasy.
   * dungeon_drip.mp3: A very sparse sound—just a single drip with a long reverb/echo every 5–10 seconds.
   * whispers.mp3: Indistinct, overlapping "ghostly" voices. Perfect for haunted houses or magical static.
   * heartbeat.mp3: A slow, rhythmic thump-thump. Use this to build tension during stealth or boss-encounters.

  2. Missing Tactical One-Shots
  These should be short (0.5 to 2 seconds) and punchy. .wav is preferred for these for lower latency, but .mp3 works too.

   * arrow_whiz.wav: A sharp "fhip" or "zip" sound.
   * shield_clash.wav: A heavy, metallic thud.
   * fireball_blast.mp3: A sudden "woosh" followed by a low-end rumble (explosion).
   * healing_glug.wav: A liquid bubbling sound or a bright, "sparkly" magical chime.
   * coin_jingle.wav: A single, crisp handful of coins clinking.
   * lock_click.wav: A sharp, mechanical "clack."
   * page_turn.wav: The sound of a single heavy parchment sheet being flipped.
   * monster_roar.wav: A deep, guttural growl or roar to signal the start of combat.

  ---

  Suggested Sources for Free Files

   1. FreeSound.org (https://freesound.org/) (Highly Recommended):
       * The gold standard. Search for "seamless loop" for your atmospheres.
       * Search for "D&D" or "RPG" to find community-made packs.
   2. Sonniss GDC Bundles (https://sonniss.com/game-audio-bundles):
       * Every year for the Game Developers Conference, Sonniss releases massive (20GB+) bundles of professional-grade SFX for free. You can find "best of" or archival links easily.
   3. Tabletop Audio (https://tabletopaudio.com/):
       * While they mostly do 10-minute tracks, they have a "Soundpad" section where you can find individual, high-quality loops and one-shots.
   4. SoundBible (https://soundbible.com/):
       * Great for quick, clean one-shots like "lock click" or "door creak."

  DM Tip for SFX Names
  When you find a file you like, just rename it to match the IDs above (e.g., 39482__user__rain.mp3 → rain_loop.mp3) and drop it into tools/sfx/. The toolkit will pick it up automatically!