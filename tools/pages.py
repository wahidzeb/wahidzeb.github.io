#!/usr/bin/env python3
"""Generates the static info pages (about, contact, privacy, terms, games/<slug>/),
sitemap.xml and robots.txt for https://zaibgames.com/.
Run via ./build.sh (or directly: python3 tools/pages.py). Edit GAME_INFO below to add
an info page for a new game. Game URLs for the sitemap are also read from the GAMES
array in index.template.html, so any card there is included automatically."""
import html, json, os, re, datetime, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zgsite

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://zaibgames.com"
EMAIL = "wahid.zeb@gmail.com"  # Zaib's decision 2026-10-20: show this address on the Contact page (mailto "Contact us" button)
ADSENSE_META = '<meta name="google-adsense-account" content="ca-pub-1924890349431110">'  # same as hub home; never remove
# AdSense loader (approved by Zaib 2026-11-26). Content pages only: home, /guides/*, /news/*, /games/* categories.
# Never on play pages (/<slug>/, separate repos), info pages, redirect stubs or the 404. No <ins> units yet.
ADSENSE_SCRIPT = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1924890349431110" crossorigin="anonymous"></script>'
ADSENSE_SCRIPT_CHILD = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1924890349431110" crossorigin="anonymous" data-tag-for-age-treatment="1"></script>'
KIDS_TFAT_PATHS = {'/games/kids/'} | {f'/guides/{s}/' for s in ['baby-kedim', 'beat-buddies', 'betta-bestie', 'critter-keep-rescue', 'dream-room', 'find-kedim', 'kedim-therapist', 'kedims-brain-doodles', 'kedims-merge-masak', 'noor-quest', 'raya-style-studio', 'silly-sprout-garden', 'sunny-acres']}
ADSENSE_PATHS = ("/guides/", "/news/", "/games/")
def adsense_script(path): return (ADSENSE_SCRIPT_CHILD if path in KIDS_TFAT_PATHS else ADSENSE_SCRIPT) if (path == "/" or path.startswith(ADSENSE_PATHS)) else ""
OWNER = "Zaib"
GA_TAG = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-0WE2FDHVM9"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-0WE2FDHVM9');
</script>"""
UPDATED = "20 October 2026"
LASTMOD = "2026-10-11"
TODAY = datetime.date.today().isoformat()
e = html.escape

# ---------------------------------------------------------------- game info
# cache-bust query for replaced thumbnails (bump when an img/<slug>.webp changes)
IMG_V = {'kedim-therapist': '?v=3', 'baby-kedim': '?v=1', 'dream-room': '?v=2'}

GAME_INFO = [
 dict(slug="moto-mayhem", name="Moto Mayhem", genre="Racing", color="#f97316",
  tagline="A motorbike combat racer: ride fast, hit hard, finish first.",
  about=["Moto Mayhem is a road-rash style motorbike racing game for phones and desktop browsers. Every race puts you on a winding highway against seven rival bikers, and the quickest way past them is often a well-timed punch or kick.",
         "Race through five tracks, from the easy curves of Sunset Coast to the icy hairpins of Frost Peak. Win cash, buy faster bikes in the garage and upgrade your engine, tires and armor to climb the standings."],
  how=["Throttle is automatic. Steer to stay on the road and dodge traffic and roadside objects.",
       "Ride alongside a rival and attack toward their side. Kicks reach further and hit harder but are slower than punches.",
       "Empty a rival's health bar to knock them off their bike for bonus cash. Grab a club for heavy hits, or knock out a rival carrying one to steal it.",
       "Watch both bars: crashes damage your BIKE (zero means wrecked), and hits drain your RIDER health (zero means you are knocked down and lose time).",
       "From Red Canyon on, a police biker patrols. Get knocked down near him and you are busted with a fine, or knock him out for a big bonus.",
       "Finish in the top 3 to unlock the next track."],
  controls=[("Steer","Hold the left/right side of the screen (Touch), slide your thumb (Drag) or tilt your phone (Tilt)","← / →"),
            ("Brake","BRAKE button","↓"),("Punch left / right","◀ PUNCH / PUNCH ▶","A / D"),
            ("Kick left / right","◀ KICK / KICK ▶","Q / E"),("Pause","II button","P / Esc")],
  features=["5 tracks: Sunset Coast, Pine Valley, Red Canyon, Neon City and Frost Peak, with rising traffic, hills and oncoming cars",
            "7 rival bikers per race with their own health bars and aggression",
            "4 bikes to buy, from the Rustbucket 250 to the Thunderbolt 1200",
            "Garage upgrades for engine, tires and armor",
            "Pickups: cash, wrench (bike repair), medkit (health), nitro (speed boost) and clubs",
            "Police patrols on later tracks",
            "Three steering modes (Touch, Drag, Tilt with calibration), vibration and sound settings",
            "Progress saved on your device"]),
 dict(slug="sky-glide", name="Sky Glide", genre="Casual", color="#ec4899",
  tagline="A hand-drawn paper plane flying game.",
  about=["Sky Glide is a one-touch flying game with a sketchbook look. You pilot a paper plane: hold to lift, release to glide, and thread your way past pencils, birds, cranes, storm clouds and even black holes.",
         "Fly through five worlds, from a school classroom to outer space, each with its own art, music, obstacles and physics. Chain near misses into combos, collect hidden stars and coins, and unlock new planes in the hangar."],
  how=["Hold anywhere on the screen to lift the plane; release to glide down.",
       "Avoid obstacles. Passing close to one without touching it gives a near-miss bonus, and near misses in a row build a combo multiplier up to x8.",
       "Collect coins and the 3 hidden stars in each level. Clear a level to unlock the next one.",
       "Pick up power-ups: Shield, Magnet, Slow-mo and Boost (Boost smashes through obstacles).",
       "Spend coins in the Hangar on new planes with different lift, glide, control and hearts.",
       "Try Endless mode to fly through all five worlds in a row and beat your best distance."],
  controls=[("Lift","Hold anywhere","Hold Space / ↑ / W or the mouse button"),
            ("Glide","Release","Release"),("Pause","Pause button (top right)","P / Esc")],
  features=["5 worlds and 20 levels: Classroom, Sunny Park, City Rooftops, Stormy Skies and Outer Space",
            "World-specific physics, such as low gravity in space and gusts and downdrafts in the storm",
            "Endless mode with rising speed and a saved best distance",
            "60 hidden stars to find",
            "7 plane designs with perks like a bigger magnet, longer power-ups or +50% coins",
            "14 goals that pay out bonus coins",
            "Music and sound effects generated live in the browser",
            "Progress saved on your device"]),
 dict(slug="horde-breaker", name="Horde Breaker", genre="Shooter", color="#ef4444",
  tagline="A top-down zombie survival shooter.",
  about=["Horde Breaker is a twin-stick style zombie shooter built for touch screens. Auto-fire is on by default: you focus on moving and dodging while your gun locks onto the most dangerous zombie.",
         "Survive five cursed maps, from Suburbia to a rain-soaked Night City. Between waves you pick roguelite power cards that stack for the run, and you can call in specials like an Air Strike or a Black Hole. The cartoon style keeps it gore-free."],
  how=["Move with the left joystick (or WASD). Your weapon aims and fires automatically.",
       "Keep moving. Brutes telegraph a charge, spitters fire acid, bloaters explode and crawlers lunge.",
       "After each cleared wave, pick 1 of 3 power cards. The perks stack for the rest of the run.",
       "Use your special when the ring is full. Kills recharge it faster.",
       "Throw grenades, drop an auto-turret and dash out of trouble; the dash gives brief invulnerability.",
       "Earn coins to buy and upgrade weapons, specials and survivor stats in the Armory."],
  controls=[("Move","Left joystick","WASD / arrow keys"),
            ("Aim + fire","Automatic (touch the right side to aim manually)","Automatic, or hold the left mouse button"),
            ("Special","Big corner button","C"),("Dash","Dash button","Space / Shift"),
            ("Grenade","Grenade button","G / right-click"),("Turret","Turret button","E / F"),
            ("Reload","Button beside the weapon panel","R"),("Switch weapon","Tap the weapon panel","Q / Tab / 1–3 / mouse wheel"),
            ("Pause","Pause button","P / Esc")],
  features=["Campaign of 5 maps and 20 levels with wave, timed-survival and boss levels, each with 3 stars",
            "Endless survival on any map with a boss every 5 waves",
            "7 zombie types and 5 named bosses",
            "19 stackable power-card perks such as Vampire, Drone Buddy and Cryo Rounds",
            "4 specials: Air Strike, Rage Mode, Black Hole and Tesla Storm",
            "8 upgradeable weapons, from pistol to minigun, plus 15 power-ups",
            "Aim modes (Auto, Assist, Manual), left-handed layout and joystick options",
            "Progress saved on your device"]),
 dict(slug="goal-frenzy", name="Goal Frenzy", genre="Sports", color="#22c55e",
  tagline="Fast, glossy arcade football (soccer).",
  about=["Goal Frenzy is an arcade football game with a 3D-perspective stadium, curling shots and over-the-top power shots. Matches are short and fast, and they play well with a thumb on a phone or on a keyboard.",
         "Play a Quick Match against the CPU, take on a friend on the same device, win the 8-team Zaib Cup, run a full League season or settle it in a Penalty Shootout. Create your own club, earn coins and upgrade your squad."],
  how=["Move with the floating joystick on the left side of the screen.",
       "Tap SHOOT to shoot; hold it for more power and swipe across the button to curl the ball.",
       "Tap PASS for a ground pass; hold it for a lob or through ball. Hold SPRINT to run faster (uses stamina).",
       "Without the ball, SHOOT becomes SLIDE (tackle) and PASS becomes SWITCH player.",
       "Fill the power meter and press POWER to unleash a special shot such as Fire Shot or Banana Curve.",
       "In penalties, swipe up toward the goal to shoot and tap where you want to dive when you are in goal."],
  controls=[("Move","Left thumb (floating joystick)","Arrows / WASD"),("Shoot / slide","SHOOT button or swipe on the right half","Space / J"),
            ("Pass / switch","PASS button or tap on the right half","X / K"),("Sprint","SPRINT (hold)","Shift / L"),
            ("Power shot","POWER","E / Q"),("Pause","Pause button","P / Esc")],
  features=["Modes: Quick Match, Zaib Cup (knockout), League (7 matchdays) and Penalty Shootout",
            "2 players on one device, each with their own half of the screen (P1 WASD, P2 arrows on keyboard)",
            "5v5 or 7v7, four difficulties from Easy to Legend",
            "7 power shots, including Phantom Shot and Sky Meteor",
            "16 fictional clubs plus your own custom club, kit and badge colours",
            "Day, dusk and night matches with slow-motion goal replays",
            "Interactive training tutorial and assisted controls",
            "Progress saved on your device"]),
 dict(slug="shuttle-smash", name="Shuttle Smash", genre="Sports", color="#0ea5e9",
  tagline="3D badminton with swipe-to-hit controls.",
  about=["Shuttle Smash is a badminton game for phones with a portrait 3D-perspective court and realistic shuttlecock physics, including drag and tumbling feathers. Your player moves to the shuttle automatically, so you only need to think about where and how hard to hit.",
         "Play a quick match against the CPU or a friend on the same phone, travel the World Tour against fictional rivals, or win the Zaib Open knockout. Earn coins for stat upgrades, rackets, outfits and power shots."],
  how=["Swipe to hit: the swipe direction sets your aim and its length and speed set the power.",
       "A short swipe plays a drop or net shot, a long swipe plays a clear or lob, and a long swipe on a high shuttle is a jump smash. Tap for an automatic shot.",
       "The power button fills during rallies. Use it for Thunder Smash, Fire Clear, Phantom Drop or Tornado Shot.",
       "In 2-player mode, sit facing each other: P1 swipes on the bottom half and P2 on the top half.",
       "Win rallies to score. Matches use rally scoring to 21 (win by 2, cap 30), or 11/15 points."],
  controls=[("Hit / aim","Swipe (direction = aim, length = power)","J / K / L soft, medium, hard; ← / → aim"),
            ("Auto shot","Tap","Space"),("Power shot","Power button","E"),("Pause","Pause button","P")],
  features=["Quick Match: 1 player vs CPU (4 difficulties) or 2 players on one phone",
            "World Tour: 10 stages across 5 day and night venues",
            "Zaib Open: 8-player knockout bracket",
            "Training: 6 challenges with a coach",
            "4 power shots, rackets, outfits and stat upgrades",
            "Slow motion, replays, commentator callouts and crowd reactions",
            "Progress saved on your device"]),
 dict(slug="kedimz-adventure", name="Kedimz Adventure", genre="Platformer", color="#f59e0b",
  tagline="A side-scrolling platformer starring Kedimz the cat.",
  about=["Kedimz Adventure is a mobile-first side-scrolling platformer. Kedimz the cat sets out to bring back the Golden Bells across five worlds of four levels each, and every world ends with a boss fight.",
         "Jump, run and paw-swipe through Meadow Hills, Sunscorch Desert, Frostbite Caverns, Ember Castle and Cloud Kingdom. Collect gems and coins, find secret bonus rooms and spend your coins on cat skins, hats and upgrades. All characters, art and music are original."],
  how=["Move left and right. Keep holding a direction and Kedimz speeds up into a run.",
       "Press JUMP to jump; hold it for a higher jump. Stomp on enemies or swipe them with your paw.",
       "Break bricks and hit blocks to find coins and power-ups. Some pipes lead to secret bonus rooms.",
       "Damage is forgiving: you shrink first, then lose a heart. Falling into a pit costs a heart and puts you back on safe ground.",
       "Collect 3 gems in each level and beat your best time. 100 coins give an extra life.",
       "Defeat the boss at the end of each world to open the next."],
  controls=[("Move","◀ ▶ buttons (or joystick)","← → / A D"),("Jump","JUMP (hold for higher)","Space / ↑ / W / Z / K"),
            ("Paw swipe / fire / ice / enter","Action button","X / J / C / Shift (↓ / S enters)"),("Pause","⏸ button","Esc / P")],
  features=["5 worlds and 20 levels with their own scenery, enemies, hazards and music",
            "5 bosses: Mole King, Scarab Pharaoh, Yeti, Magma Golem and Storm Owl",
            "Power-ups: Size Up, Fire Paw, Ice Paw, Wings (double jump), Coin Magnet and Star",
            "World map with 3 gems per level and best times",
            "Shop with cat skins, hats and upgrades",
            "Checkpoints, moving and falling platforms, springs, spikes and lava",
            "Button or joystick controls, adjustable button size and left-handed layout",
            "Progress saved on your device"]),
 dict(slug="meowstronauts", name="Meowstronauts", genre="Shooter", color="#a855f7",
  tagline="Two space cats fly their rockets across the galaxy. Play solo or 2-player co-op.",
  about=["Meowstronauts is an arcade space flyer and shooter for phones and desktop browsers. Sunny the yellow cat and Shadow the black cat ride their rockets across six planets to get home. Along the way they dodge asteroids, collect fish stars and blast space mice and robots.",
         "Each planet has its own look, music, hazards and boss: Moon Cheese, Candy Planet, Ice Comet, Lava World, Black Hole and finally Home: Purrth. Play alone and swap between the two cats at any time, or team up with a friend on the same phone. All characters, art and music are original."],
  how=["Drag anywhere on the screen to fly. Your cat follows your finger's movement and shoots automatically.",
       "Tap the big button to use your cat's power. Sunny's Sun Shield blocks and reflects bullets. Shadow's Shadow Cloak phases through everything and ends with a burst.",
       "Collect fish stars to fill the MEOW meter, then unleash a Mega Meow shockwave that clears every bullet on screen.",
       "In 1 Player the other cat flies as a sidekick. Tap SWAP to switch cats; each cat has its own power cooldown.",
       "In 2 Players, Player 1 drags on the left half and Player 2 on the right half. Fly into a knocked-out friend's bubble to rescue them.",
       "Shoot the glowing ? UFOs to get power-ups, and beat the boss at each planet to unlock the next one."],
  controls=[("Fly","Drag anywhere (or floating joystick)","WASD / Arrow keys"),("Cat power","Big button","Space"),
            ("Mega Meow","MEOW button","E"),("Swap cats (1P)","SWAP button","Shift / Q"),("Pause","⏸ button","Esc / P")],
  features=["6 planets with their own scenery, hazards, music and boss fights",
            "Two cats with different weapons and powers, with cat swapping in 1 Player",
            "2-player co-op on one phone with full multi-touch",
            "Power-ups: Mega Laser, Fish Magnet, Bubble Shield, Mega Meow, Mini-Cats, Rocket Boost, Time Purr, Double Shot and Extra Heart",
            "3 stars per planet, 18 missions and an Endless Voyage mode that saves your best distance",
            "Shop with rocket upgrades, 12 costumes and 7 rocket skins",
            "Easy, Normal and Hard difficulty with warnings before every hazard",
            "Progress saved on your device"]),
 dict(slug="fin-frenzy", name="Fin Frenzy", genre="Arcade", color="#06b6d4",
  tagline="Be the shark: eat fish, grow bigger and battle ocean bosses.",
  about=["Fin Frenzy is an underwater arcade game for phones and desktop browsers. You play a hungry shark that starts small and grows by eating fish. Your hunger bar keeps dropping, so you have to keep eating, while avoiding predators, mines, jellyfish and harpoons.",
         "Dive through five zones: Coral Reef, Shipwreck Bay, Arctic Ice, Deep Sea and The Abyss, where the only light comes from glowing creatures. Each zone has five levels and ends with a boss fight. Earn coins to unlock new sharks from the Hammerhead to the Megalodon and fit them with gadgets like a jetpack and a laser visor."],
  how=["Drag anywhere on the screen to steer with a floating joystick, or switch to follow-finger mode in Settings.",
       "Swim into fish that are smaller than you to eat them. Auto-bite is on by default. Bigger fish glow red: stay away until you have grown.",
       "Keep the hunger bar full. Eating quickly builds a combo, and filling the Frenzy meter makes you faster and lets you eat almost anything for a short time.",
       "Tap BOOST (or double-tap) for a burst of speed and BITE for a strong bite. Boost uses stamina, which refills on its own.",
       "Pick up power-ups such as Magnet, Bubble Shield, Jet Boost, Laser, Mega Bite, Heal and Gold Rush.",
       "Complete each level's goal to earn up to 3 stars. In boss levels, eat and grow first, then bite the boss when it is tired or stunned to deal critical damage."],
  controls=[("Swim","Drag anywhere (floating joystick) or follow your finger","WASD / Arrow keys"),("Boost","BOOST button or double-tap","Space / Shift"),
            ("Bite","BITE button (auto-bite is on by default)","X / J"),("Pause","II button","P / Esc")],
  features=["5 ocean zones with 25 levels, each with a different goal, plus an Endless mode for each zone that saves your best score",
            "5 bosses: King Crab, The Iron Tide submarine, Frost Narwhal, Giant Squid and Abyss Angler",
            "6 sharks to unlock and upgrade: Reef Shark, Hammerhead, Mako, Tiger Shark, Great White and Megalodon",
            "Gadgets with 5 upgrade levels each: Jetpack, Laser Visor, Coin Magnet, Armor Plates, Big Belly and Frenzy Charm",
            "Combos, Frenzy mode, Gold Rush, treasure chests, missions and Lucky Shell revives",
            "Light rays, caustics, parallax scenery and glowing deep-sea creatures",
            "Stick or follow-finger controls, left-handed layout, graphics quality, sound, music and vibration settings",
            "Progress saved on your device"]),
 dict(slug="bus-bonanza", name="Bus Bonanza", genre="Puzzle", color="#eab308",
  tagline="Untangle a packed parking lot and get every passenger onto the vehicle that matches their colour.",
  about=["Bus Bonanza is a traffic-jam passenger puzzle for phones and desktop browsers. A long, winding queue of passengers waits in colour runs. Below it, a packed lot holds glossy cars, vans and buses parked at all kinds of angles, and each one has an arrow on its roof. Tap a vehicle to drive it out, park it, and watch the matching passengers walk over and climb aboard.",
         "Hundreds of levels, every one of them solvable, and the difficulty climbs smoothly with a few breather levels mixed in. Every five levels the scenery changes between beach, city, snow and night. You earn coins by winning levels and spend them on power-ups and extra parking spots."],
  how=["Tap a vehicle to drive it out of the lot. Vehicles only drive forward, the way their arrow points. If another vehicle is in the way, it bumps and shakes and stays put.",
       "A vehicle that gets out drives around the ring road into a free parking spot. Passengers at the front of the queue board a parked vehicle of their colour. Cars seat 4, vans 6 and buses 10. A full vehicle leaves and frees its spot.",
       "You run out of space when every spot is taken and the next passenger matches none of the parked vehicles. Dig out the colour the queue needs next before you fill your spots with the wrong ones.",
       "Power-ups: VIP flies any vehicle, even a blocked one, to the VIP spot. Arrange sorts the queue. Jumble reshuffles the colours of the vehicles in the lot. Undo takes back a move. The three locked spots can be opened with coins for one level.",
       "If you run out of space, you can undo, continue for coins or retry. Finishing without power-ups earns 3 stars."],
  controls=[("Drive a vehicle","Tap it","Mouse click"),("Power-ups","Buttons along the bottom (lower left in landscape)","U or Z for Undo"),("Pause","II button","Esc")],
  features=["Hundreds of levels, every one of them solvable, plus level select with stars",
            "Cars, vans and buses (4, 6 and 10 seats) at free angles, each with a direction arrow",
            "A long, winding passenger queue in colour runs, with cute bobbing passengers who walk over to board",
            "A parking row with a VIP spot and three spots you can unlock",
            "VIP, Arrange and Jumble power-ups with count badges, plus Undo",
            "Beach, city, snow and night themes that change every five levels",
            "Glossy pseudo-3D vehicles with soft shadows, bump-and-shake collisions, particles, and music and sound effects",
            "Portrait, landscape and desktop layouts, with progress saved on your device"]),
 dict(slug="neon-dash", name="Neon Dash", genre="Arcade", color="#22d3ee",
  tagline="One tap, 200 neon levels: jump the spikes and dash to the finish gate.",
  about=["Neon Dash is a one-tap rhythm runner for phones and desktop browsers. A glowing cube races through a synthwave city on its own, and your only job is to jump at the right moment to clear pink spikes and purple blocks on the way to the finish gate.",
         "There are 200 levels. Each one has a fixed layout, so practice pays off, and each one can be beaten with fair timing. Later levels are faster and packed tighter. Every level has its own synthwave track and color theme, and the coins you collect unlock 44 neon cube skins."],
  how=["Your cube moves forward automatically. Tap the screen, or press Space, the Up arrow or W, to jump.",
       "Touching a spike or a block ends the run. You cannot stand on blocks, so jump clean over everything.",
       "Hold the button to jump again the moment you land. This is the easiest way through tight runs of spikes, and a short input buffer also catches taps that come slightly early.",
       "Grab the yellow coins floating in the air. Finishing a level gives 5 bonus coins and unlocks the next one.",
       "The bar at the top shows your progress, and a yellow mark shows your best run on that level. After a crash, tap to retry straight away.",
       "Spend coins in the Skin Shop. Tip: in portrait you see less of the track ahead, so turning your phone sideways helps on later levels."],
  controls=[("Jump (hold to keep jumping)","Tap / hold anywhere","Space, Up arrow or W"),("Pause","II button","P / Esc"),("Restart level","Pause, then Restart","R")],
  features=["200 levels with fixed layouts, all beatable, with unlocks and best percentage per level",
            "44 neon cube skins to buy with coins",
            "Synthwave city with parallax, a striped sun, a moving grid floor, glow, trails, particle bursts and screen shake",
            "10 synthwave music tracks and sound effects",
            "Hold-to-jump, an input buffer and a resume countdown after pausing",
            "Plays in portrait or landscape and pauses itself when you switch tabs",
            "Sound, music and vibration settings, with progress saved on your device"]),
dict(slug="kedim-therapist", name="Kedim Therapist", genre="Casual", color="#f97316",
  tagline="A cozy, funny therapy office run by a cat: help 12 silly animal patients feel better.",
  about=["Kedim Therapist is a cozy comedy game for phones and desktop browsers. You play as Dr. Kedim, a ginger tabby therapist with a red scarf, a dry wit, a Ph.D. in Napping and a habit of knocking things off his desk. Silly animal patients visit his office with funny problems, and your replies decide how the session goes.",
         "There are 36 story sessions with 12 patients, including a dog terrified of the mailman, a goldfish with a three-second memory, a ghost afraid of the dark and a dragon with anger issues. Each patient comes back for a three-part story and graduates with a celebration. Between sessions you can decorate the office, dress up Kedim, read his patient notebook, and take on endless walk-ins and a daily patient. The writing is kind and family-friendly, with the occasional gentle mental-health tip."],
  how=["Tap the dialogue box to read the patient's lines. When it is your turn, pick a reply marked Kind, Funny or Wise.",
       "Good replies raise the mood meter at the top. Silly ones cause comic disasters (feathers, flames, fleeing patients) and lower it.",
       "Each session includes a therapy mini-game: Breathe With Me, Untangle Thoughts, Feelings Match, Worry Jar, Ink Blot Test, Purr Therapy or Whack-a-Thought. A better score gives a bigger mood boost.",
       "The final mood sets the star rating. Two or more stars moves the story forward, and each review earns coins.",
       "Stuck? Tap the Insight Nap button: Kedim naps and highlights the best reply.",
       "Spend coins in the Shop on office decor, outfits, fur colors and upgrades. Cozy decor makes patients arrive in a better mood. After the first two sessions the Walk-in Clinic opens, with random patients and a double-coin daily patient."],
  controls=[("Advance dialogue","Tap the dialogue box","Space / Enter"),("Choose a reply","Tap a reply","1, 2 or 3"),("Mini-games","Tap, drag or hold (shown on each intro card)","Mouse"),("Pet Kedim / knock items over","Tap Kedim or the desk items","Mouse"),("Pause","II button","P / Esc")],
  features=["36 story sessions with 12 animal patients, follow-up stories and graduation celebrations",
            "Branching Kind, Funny and Wise replies with comic results for the wrong ones",
            "7 therapy mini-games",
            "Shop with 30 office decorations, 21 Kedim outfits, 9 fur colors and 5 upgrades",
            "Kedim's Notebook of patient files, a weekly appointment calendar and 26 achievements",
            "Endless walk-in clinic and a daily patient with streaks",
            "Typewriter speech bubbles with animal babble voices, and lo-fi music and sound effects",
            "Plays in portrait or landscape, pauses when you switch tabs, and saves progress on your device"]),
dict(slug="baby-kedim", name="Baby Kedim", genre="Casual", color="#ec4899",
  tagline="A cozy virtual pet game: raise baby Kedim the black cat and watch him grow up.",
  about=["Baby Kedim is a virtual pet game for phones and desktop browsers. Kedim is a cute baby black cat who needs food, fun, a bath and sleep. Rings on the room buttons show how he feels, and caring for him keeps him happy.",
         "A happy Kedim grows from Kitten to Kid, Teen and Adult. The mini-game he plays most decides whether he grows up as Therapist Kedim, Snack-Swing Kedim or Adventurer Kedim. Kedim never gets hurt: if you forget him he just gets sulky or messy and stops growing until you care for him again."],
  how=["Kitchen: drag a food to Kedim's mouth.",
       "Bathroom: rub the soap all over him, then tap Rinse.",
       "Bedroom: tap Lights off for a nap. He wakes up when he is rested.",
       "Playroom: pet him for purrs, throw the ball, talk to him and play mini-games for coins.",
       "Spend coins on hats, collars, glasses and decor for his home.",
       "Keep all his needs up so he keeps growing toward his grown-up form."],
  controls=[("Feed","Drag food to Kedim's mouth","Mouse drag"),("Bath","Rub the soap over Kedim, then tap Rinse","Mouse drag"),("Pet / play","Tap or stroke Kedim, tap the ball","Mouse"),("Pause","II button","Esc")],
  features=["Four rooms: Kitchen, Bathroom, Bedroom and Playroom",
            "6 mini-games: Snack Swing, Fish Catch, Feel-Good Clinic, Yarn Pop, Kedim Dash and Treasure Dive",
            "Grows from Kitten to Kid, Teen and Adult, with 3 grown-up forms",
            "Dress-up items like hats, bows, scarves and glasses, plus home decor and themes",
            "Gentle care: Kedim never gets hurt, he only gets sulky when you forget him",
            "Sound and music settings, with progress saved on your device"]),
dict(slug="block-glide", name="Block Glide", genre="Puzzle", color="#8b5cf6",
  tagline="Slide soft clay blocks through matching color gates and clear the board.",
  about=["Block Glide is a cozy color block sliding puzzle for phones and desktop browsers. The board is packed with chunky clay blocks in tetromino-like shapes, and the walls around it have colored gates. Drag a block to a gate of its own color and it slides out of the board.",
         "There are 160 levels across 8 themed chapters. Every one can be cleared within its timer or move limit. There is also a fresh Daily Challenge each day with a streak counter. Spend the coins you win on block skins, color themes and boosters."],
  how=["Drag a block to slide it around the grid. Blocks can't pass through other blocks or walls, so you often have to move a few out of the way first.",
       "When a block touches a gate of the same color and fits inside the gate's width, it whooshes out. Clear several in a row for a combo.",
       "Clear every block to win. Most levels have a timer, which starts on your first move, or a move counter. Finishing with plenty left earns 3 stars.",
       "Watch for the new mechanics: arrow blocks that only slide one way, ice blocks that thaw as you clear others, two-color layered blocks, locks that open when the key block leaves, board stars worth coins, swirl blocks you tap to rotate, gates that change color, and bombs that count down with each move.",
       "Boosters: Hammer smashes one block, Freeze stops the timer for 12 seconds, Vacuum removes every block of one color, Undo takes back a move, and Extra adds 5 moves or 15 seconds."],
  controls=[("Move a block","Drag it","Mouse drag"),("Rotate a swirl block","Tap it","Click"),("Boosters","Buttons along the bottom (right side in landscape)","1-5, U or Z for Undo"),("Pause / restart","II button","P / Esc, R")],
  features=["160 levels in 8 chapters, all beatable, with a level map and up to 3 stars per level",
            "Arrow, ice, layered, locked, rotating and bomb blocks, shifting gates and collectible stars",
            "A Daily Challenge generated in your browser, a streak counter, a 7-day gift calendar and 14 achievements",
            "5 boosters: Hammer, Freeze, Vacuum, Undo and Extra moves/time",
            "Shop with 6 block skins (including Block Buddies with blinking faces) and 6 color themes",
            "Soft 3D clay blocks, snappy dragging with a ghost preview, particle exits, combos, confetti, and music and sound effects",
            "Tutorial hand hints, color-blind symbols, sound, music, vibration and graphics settings, with progress saved on your device"]),
dict(slug="horizon-pilot", name="Horizon Pilot", genre="Simulation", color="#38bdf8",
  tagline="A 3D flight game: fly 7 planes through 25 missions over an island world.",
  about=["Horizon Pilot is a 3D flying game for phones and desktop browsers. You start in a small trainer at Zaib International and explore an island with mountains, valleys, lakes, a coastline, cities and 7 airports, under day, dusk, night and storm skies.",
         "The career has 25 missions: ring courses, landings and crosswind landings, splashdowns, cargo drops, firefighting, sea rescues, air shows, an engine failure, a jammed landing gear and jet races. Earn coins and XP to rank up, buy new planes, upgrade engines and paint them in new liveries. Free Flight hides 30 golden stars, and there is a new Daily Challenge every day."],
  how=["Push the throttle (right slider) up, roll down the runway and gently pull back on the stick to take off.",
       "Drag the stick (left side) to bank and climb or dive. Let go and the assisted controls level the wings for you. Hold the stick all the way to one side for a full roll, or all the way up or down for a loop.",
       "Follow the objective at the top of the screen and the green markers: fly through rings, reach waypoints or find the target.",
       "To land, line up with the runway, lower the GEAR and FLAPS, slow down and follow the glide path dots. Touch down gently and hold BRAKE to stop.",
       "Switch cameras with CAM: chase, cockpit with instruments, or cinematic. AUTO lets the autopilot fly when you need a break (it caps that mission at 2 stars)."],
  controls=[("Steer / pitch","Virtual stick on the left, or tilt your phone","Arrows / WASD"),("Throttle","Slider on the right","Shift / Ctrl, R / F, 1-0"),
            ("Gear / flaps","GEAR and FLAPS buttons","G / V"),("Brake","Hold BRAKE","B"),("Rudder","Automatic in assisted mode","Q / E"),
            ("Action (drop, water, smoke)","Action button","Space"),("Camera","CAM button","C"),("Pause","II button","P / Esc")],
  features=["Real 3D graphics: terrain, ocean, clouds, cities, airports with runway lights and PAPI, and day, dusk, night and storm skies",
            "7 aircraft: Sparrow trainer, Bumblebee biplane, Pelican floatplane, Hornet aerobatic, Falcon business jet, Atlas airliner and Viper fighter",
            "An arcade-sim flight model with assisted controls, stalls, flaps, gear, wind and turbulence",
            "25 career missions with briefings, maps and up to 3 stars each",
            "Free Flight with 30 golden stars, plus a Daily Challenge with a streak bonus",
            "Upgrades, liveries, smoke colours, coins, XP and ranks",
            "Chase, cockpit and cinematic cameras, glide-path guidance, and an interactive tutorial",
            "Sound effects, automatic graphics quality, and progress saved on your device"]),
dict(slug="haulway-heroes", name="Haulway Heroes", genre="Simulation", color="#f59e0b",
  tagline="A 3D trucking career: haul tricky cargo across highways, hairpins and storms, then back into the dock.",
  about=["Haulway Heroes is a 3D truck-driving game for phones and desktop browsers. You start with a small cab-over truck in Port Bayu and take contracts from the job board: general goods, electronics, fragile glass, livestock, fuel, logs, new cars, and oversized loads that follow an escort car.",
         "Each route is a real 3D road through highways, cities with traffic lights, mountain hairpins, deserts, snowy passes, fog and rainy nights, with a full day and night cycle. Along the way you meet AI traffic, gas stations, weigh stations, toll gates and speed cameras. At the end you reverse the articulated trailer into the loading bay. Earn money and XP to buy 6 trucks, including the hand-painted Rangeela art truck, plus trailers, upgrades, paint, decals, lights and horns."],
  how=["Pick a contract on the job board. Harder cargo pays more: glass and cattle hate rough driving, and fuel and oversized loads are heavy.",
       "Press GAS to drive and BRAKE to slow down. Steer with the on-screen wheel, by tilting your phone, or with the arrow buttons (choose in Settings). The gearbox is automatic unless you pick manual.",
       "Follow the blue GPS line on the minimap. Keep to the speed limit, stop at red lights, slow down for toll gates and pull into weigh stations when asked. Refuel at gas stations before the tank runs dry.",
       "Long trailers cut corners, so take hairpins wide and slowly. Turning too sharply in reverse can jackknife the trailer.",
       "At the depot, stop, tap D to switch to R, and back the trailer into the glowing bay. The dock panel shows your alignment. Tap Auto-park if you want the yard crew to do it for a smaller bonus.",
       "You earn stars and pay for time, cargo damage, comfort and clean driving. Spend it in the Garage and Shop, try Free Roam, the Daily Challenge and 8 parking challenges, or take the guided first delivery."],
  controls=[("Gas / brake","GAS and BRAKE pedals","Up / Down or W / S"),("Steer","Steering wheel, tilt, or arrow buttons","Left / Right or A / D"),
            ("Drive / reverse","D / R button","R"),("Gears (manual)","+ and - buttons","Z / X"),("Handbrake","P button","Space"),
            ("Horn / indicators / lights","Horn, arrow and light buttons","H, Q / E, L"),("Cruise control","CC button","K"),("Camera","Camera button","C"),("Pause","II button","P / Esc")],
  features=["Real 3D graphics: trucks, articulated trailers, terrain, cities, mountains, deserts and snow, with a day and night cycle, headlights, rain with wipers, fog and snow",
            "Truck physics with trailer off-tracking, jackknifing, air brakes, damage and fuel",
            "8 cargo types, including fragile glass, livestock, fuel tankers, logs, car carriers and escorted oversized loads",
            "AI traffic, traffic lights, gas stations, weigh stations, toll gates and speed cameras",
            "Reverse docking with an alignment guide and optional auto-park",
            "6 trucks and several trailers, upgrades, paint, decals, lights and horns",
            "Career with XP, levels and a city map, plus Free Roam, a Daily Challenge, 8 parking challenges and a guided tutorial",
            "Chase, cab and top cameras, a rear-view mirror, minimap with GPS, and engine, horn, rain and radio sounds"]),
dict(slug="chai-tycoon", name="Chai Tycoon", genre="Idle", color="#ea580c",
  tagline="Grow a tiny roadside chai stall into a chai empire of dhabas, cafés and a delivery fleet.",
  about=["Chai Tycoon is an idle tycoon game for phones and desktop browsers with a South Asian street-food feel. You start with a single roadside chai stall. Customers in kurtas, topis, dupattas and turbans line up for steaming kulhads, and the chaiwala pours each one from a height.",
         "Grow from the stall into 8 businesses: Paratha Tawa, Samosa Counter, Lassi Bar, Highway Dhaba, City Cafés, Delivery Fleet and Chai Export Co. Each one opens up along the bazaar as you buy it, with rickshaws, delivery bikes and a truck-art export truck on the road and a day and night cycle overhead. Hire managers to automate everything, earn while you are away, and Franchise for Stars that make every new run faster."],
  how=["Tap the street scene to serve chai. Every tap pays you and starts any shop that is waiting for you.",
       "Buy more of each shop with the BUY button (x1, x10, x100, NEXT milestone or MAX). Owning 25, 50, 100, 200, 300 and 400 of a shop doubles its speed, and getting every shop to 10, 25, 50 and more doubles all profits.",
       "Hire a manager for each shop in the Managers tab so it keeps running by itself. Shops with a manager also earn while you are away, up to an offline cap (2 hours at first), and a welcome-back summary shows what they made.",
       "Buy upgrades to multiply profits. Watch for timed events: the Cricket Match Rush (all profits x3), the Eid Special, Monsoon Pakora Time and the Wedding Order tap challenge. Catch the golden kulhad when it floats by.",
       "When your Franchise tab shows enough Stars, franchise: you start over, but each unspent Star adds 2% profit forever. You can also spend Stars on perks like Family Recipe (profits x2), Long Naps (longer offline time) and Head Start.",
       "Claim the daily reward to build a 7-day streak that ends with a permanent Golden Kettle bonus, and collect 54 achievements for +1% profit each."],
  controls=[("Serve chai / catch golden kulhad","Tap the street","Space / Enter"),("Buy shops","BUY buttons","1-8, X changes the amount"),("Hire managers","Managers tab","Shift + 1-8"),("Switch tabs","Bottom tabs (side in landscape)","Tab"),("Pause","II button","P / Esc")],
  features=["8 businesses from a roadside chai stall to a chai export company, each with its own speed, profit and cost curve",
            "Managers that automate shops, plus offline earnings with a cap and a welcome-back summary",
            "Speed and profit milestones, empire milestones and 106 upgrades",
            "Franchise prestige with Stars and 7 permanent perks",
            "Timed events: Cricket Match Rush, Eid Special, Monsoon Pakora Time and the Wedding Order, plus golden kulhads",
            "7-day daily reward streak, 54 achievements, rank titles and big-number formatting (K, M, B, T, aa, ab...)",
            "Animated street-food scene with walking customers, steam, truck art, rickshaws, delivery bikes and a day and night cycle",
            "Tabla and sitar-style music and sound effects, with progress saved on your device"]),
dict(slug="noodle-clash", name="Noodle Clash", genre="Arcade", color="#ff4fa3",
  tagline="A snake battle arena: eat glowing orbs, boost, and make clever AI snakes crash into you.",
  about=["Noodle Clash is a snake battle arena game for phones and desktop browsers. You start as a short noodle in a neon arena full of glowing orbs. Eat them to grow longer and thicker, climb the live leaderboard and take the crown. It runs completely offline against AI snakes, so there is no waiting for a server.",
         "The AI snakes have real personalities. Hunters chase heads and cut across their path, cowards flee from anything bigger, encirclers coil around smaller snakes and tighten the loop, and grazers chase the richest food. Play the endless Classic arena, a 3-minute Rush with double orbs, a Battle Royale where the zone shrinks until one snake is left, or a split-screen Duo where two players share one phone in landscape."],
  how=["Steer your snake. On a phone, drag anywhere to use the floating joystick, or switch to Follow finger in Settings. On a computer, point with the mouse or use the arrow keys (or A and D).",
       "Eat the glowing orbs to grow. The big, bright orbs come from snakes that crashed, so they are worth a lot.",
       "Hold the lightning button, tap with a second finger, or hold the mouse button or Space to boost. Boosting is fast but burns length and leaves a trail of orbs behind you.",
       "Any snake whose head touches another snake's body explodes. Boost in front of rivals so they run into you, coil around smaller snakes to trap them, and never touch a body with your own head. The red border is deadly too.",
       "In Battle Royale, stay inside the purple zone. Outside it you shrink quickly. In Rush and Duo you respawn, and whoever is longest when the timer ends wins.",
       "Earn coins from length, clashes, daily missions and achievements, and spend them on skins and patterns in the Shop."],
  controls=[("Steer","Floating joystick or follow finger","Mouse, Left / Right or A / D"),("Boost","Lightning button or second finger","Mouse button, Space, Up or W"),
            ("Pause","II button","P / Esc"),("Duo player 1","Left half joystick + boost","A / D, W or Shift"),("Duo player 2","Right half joystick + boost","Left / Right, Up or Enter")],
  features=["4 modes: endless Classic, 3-minute Rush, Battle Royale with a shrinking zone, and a 2-player split-screen Duo",
            "Smart AI snakes: hunters, cowards, encirclers and grazers with different skill levels and obstacle avoidance",
            "Smooth, curvy snakes with boost trails, glowing orbs and explosive crashes",
            "Live leaderboard with a crown for the leader, plus a minimap",
            "18 skins and 8 patterns, including animated Neon Pulse, bought with coins",
            "3 daily missions, 19 achievements and an interactive tutorial",
            "Many snakes on screen at a smooth frame rate thanks to spatial hashing and automatic graphics quality",
            "Music and sound effects, and progress saved on your device"]),
dict(slug="gobble-hole", name="Gobble Hole", genre="Arcade", color="#7b3cff",
  tagline="A 3D city eater: drag a black hole around and swallow everything smaller than you, up to whole skyscrapers.",
  about=["Gobble Hole is a 3D arcade game for phones and desktop browsers. You control a hungry black hole in a colourful low-poly world. Anything smaller than the hole tips over and falls in: traffic cones, bins, benches, people, lamp posts, trees, cars and buses. Every bite makes you bigger, until you can swallow houses, shops and whole skyscrapers, which sink into the ground with a rumble.",
         "Play on four maps: Sunny City with roads, parks and parking lots, Coco Beach with umbrellas, boats and hotels, Hayday Farm with fields, animal pens, barns and a windmill, and Orbit Station with rovers, domes and a rocket. Classic mode gives you 2 minutes against 7 AI holes that grow, hunt and run away. Solo mode asks you to eat the whole map for three stars, and in Battle the safe zone shrinks until only one hole is left."],
  how=["Drag anywhere on the screen to move your hole, like a floating joystick. On a computer, use WASD or the arrow keys, or drag with the mouse.",
       "Anything smaller than your hole falls in when you move over it. Start with cones, people and bins, then move on to benches, trees and cars as you grow.",
       "The bar under your score fills as you grow. Each new size lets you swallow bigger things: buses, then houses, then towers.",
       "In Classic, a hole that is clearly bigger than another can swallow it. Chase smaller holes for big bonuses and keep away from bigger ones. If you are eaten, you respawn after a moment with half your size.",
       "In Solo there are no rivals. Clear the map before the 2 minutes run out: 50% earns one star, 80% two and 100% three. Arrows point to the last few objects.",
       "In Battle there are no respawns. Stay inside the safe zone, because holes outside it shrink and disappear. Be the last hole standing, or the biggest when time runs out.",
       "Earn coins every round and spend them on hole skins, trails and new maps. Finish the 3 daily missions and unlock achievements for bonus coins."],
  controls=[("Move","Drag anywhere (floating joystick)","WASD / arrow keys, or drag with the mouse"),("Pause","II button","P / Esc")],
  features=["Satisfying eating physics: objects teeter on the rim, tumble in and buildings sink with a shake",
            "Classic rounds against 7 AI holes with a live leaderboard, Solo 100% challenges with stars, and Battle with a shrinking zone",
            "4 maps (city, beach, farm and space station) with around 50 kinds of objects, moving cars, buses, tractors, rovers, people and animals",
            "13 hole skins, including Rainbow, Galaxy and Royal Gold, and 9 trails such as hearts, fire and confetti",
            "3 daily missions, 16 achievements and an interactive tutorial",
            "Smooth 3D graphics with automatic quality settings, so it plays well on phones",
            "An x-ray outline that keeps your hole visible behind tall buildings",
            "Music and sound effects, and progress saved on your device"]),
dict(slug="kedim-snack-swing", name="Kedim's Snack Swing", genre="Puzzle", color="#ff9d3c",
  tagline="A rope-cutting physics puzzle: cut the ropes and swing the fish treat into Kedim the cat's mouth.",
  about=["Kedim's Snack Swing is a physics puzzle game for phones and desktop browsers. Kedim, the orange cat from Kedimz Adventure and Kedim Therapist, is hungry. His fish treat hangs from ropes, and you cut them so it swings, flies and drops straight into his mouth. Kedim follows the treat with his eyes, opens his mouth wider as it gets close, chomps happily when you feed him and sulks when it falls.",
         "There are 120 levels in 6 themed snack boxes: Kitchen, Garden, Toy, Space, Magic and Spooky. New ideas arrive one at a time: bubbles, air cushions, spikes, moving pins, auto-ropes, the gravity switch, bouncy pads, portals and timed spiders. Every level has 3 stars to collect and can be solved. There is also a daily level with a streak bonus, a shop with 9 treat skins and 11 hats, and 20 awards."],
  how=["Swipe (or drag with the mouse) across a rope to cut it. One swipe can cut several ropes, so aim carefully.",
       "Time your cuts: let the treat swing and cut at the right moment so it flies toward Kedim.",
       "Collect the 3 stars on the way. Stars unlock the next snack boxes.",
       "Bubbles lift the treat. Tap the treat to pop the bubble. Tap an air cushion to blow the treat the way it points, and tap the gravity button to flip gravity.",
       "Avoid spikes, and cut a rope before its spider crawls down to steal the treat. Portals teleport the treat but snap any ropes still attached. Green rings grab the treat with a new rope.",
       "Stuck? Use a hint to watch the full solution. You start with 3 hints and can buy more with coins you earn by finishing levels."],
  controls=[("Cut a rope","Swipe across it","Drag with the mouse, or 1-9"),("Pop the bubble","Tap the treat","Space"),("Air cushion","Tap it","Q / E"),
            ("Gravity switch","Tap it","G"),("Restart / hint","HUD buttons","R / H"),("Pause","II button","P / Esc")],
  features=["120 physics puzzles in 6 themed boxes, plus a daily level",
            "Smooth rope physics with swinging, slack and dangling cut ends",
            "10 mechanics: ropes, bubbles, air cushions, spikes, moving pins, auto-ropes, gravity switch, bouncy pads, portals and timed spiders",
            "3 stars per level, and every level can be solved",
            "Hints that replay the full solution",
            "Shop with treat skins and hats for Kedim, coins, and 20 awards",
            "An expressive cartoon cat: idle, hungry, happy and sad animations",
            "Music and sound effects, and progress saved on your device"]),
dict(slug="fortress-frontline", name="Fortress Frontline", genre="Strategy", color="#d4a017",
  tagline="A fantasy tower defense game: build, upgrade and hold the line against goblins, flyers and bosses.",
  about=["Fortress Frontline is a tower defense game for phones and desktop browsers, inspired by Kingdom Rush. Build towers on stone spots beside winding roads and stop waves of monsters before they reach your castle gate. It has a rich top-down cartoon look with spell effects, explosions and lightning, and it plays in both portrait and landscape.",
         "There are 30 handcrafted levels across 4 worlds: Greenvale, Sandspire Dunes, Frostpeak Pass and Ashen Wastes. Every world ends with a boss: the Gorehorn Warlord, the Sandmaw Worm, Varkoth the Frost Wizard and Infernax the Fire Drake. You earn up to 3 stars per level and spend them in a permanent upgrade tree, and endless mode tests how many waves you can survive."],
  how=["Tap an empty stone spot to open the build menu. Tap a tower once to see its stats, then tap again to build it.",
       "Archers hit ground and air, Artillery deals splash damage to ground troops, Mages pierce armour and Frost towers slow enemies.",
       "Tap a tower to upgrade it. After 3 tiers, choose 1 of 2 specialised branches, such as the Ranger Lodge or the Volley Bastion, or the Storm Spire or the Void Obelisk.",
       "Tap the skull flag (or Next Wave) to call the next wave early. You get bonus coins and shorter ability cooldowns.",
       "Use Meteor Strike to blast groups and Reinforcements to block the road with soldiers. Both recharge over time.",
       "Watch for healers, splitters, burrowers, summoners and flyers, and keep 18 or more lives for three stars."],
  controls=[("Build / select","Tap a spot or tower","Click, or 1-4 to choose"),("Upgrade / sell","Radial menu","U / Enter, S"),("Next wave","Skull flag or button","Space / N"),
            ("Meteor Strike","Meteor button, then tap","Q"),("Reinforcements","Soldiers button, then tap","W / E"),("Speed / pause","1x and II buttons","F, P / Esc")],
  features=["30 handcrafted levels in 4 worlds, each with a boss fight",
            "4 towers with 3 tiers and 2 specialised branches each",
            "17 enemy types: fast, armoured, flying, healers, splitters, burrowers, summoners and more",
            "Meteor Strike and Reinforcements hero abilities with cooldowns",
            "Early wave calls for bonus coins",
            "3-star ratings and a permanent star upgrade tree",
            "Endless mode, an encyclopedia and 1x/2x speed",
            "Music and sound effects, and progress saved on your device"]),
dict(slug='number-dash', name='Number Dash', genre='Puzzle', color='#4cb8ff',
  tagline='A fun math runner: steer through + − × ÷ gates, answer quick sums and grow your number to beat the Number Monster.',
  about=['Number Dash is a math runner for phones and desktop browsers, made for young kids and grown-ups alike. Your Number Buddy starts at 1 and dashes down a bright track. Every gate shows a sum: + and × gates make your number grow, − and ÷ gates make it shrink. Choosing well is the real puzzle: +10 beats ×2 when your number is small, but ×2 wins once it is big.', 'Quiz doors ask a quick question, like 7 + 5 or 6 × 8, and running through the right answer adds it to your number. At the end of every level a Number Monster waits with its own number. Be bigger and you win, and the closer you get to the best possible number, the more stars you earn. There are 60 levels across six worlds (Sunny Meadow, Desert Dunes, Candy Land, Snowy Peaks, Tropic Beach and Starry Space), 12 Buddies to unlock with coins, and three math levels: Easy (adding and taking away), Medium (times tables) and Hard (big sums, dividing and squares).'],
  how=['Drag left or right anywhere on the screen (or use the arrow keys) to steer your Number Buddy.', 'Blue gates (+ and ×) make your number bigger. Red gates (− and ÷) make it smaller. When both gates are blue, work out which one gives the bigger number.', 'On quiz doors, work out the sum on the red banner and run through the door with the right answer to add it to your number.', 'Dodge the grumpy minus clouds and collect coins along the way.', "Reach the finish with a number bigger than the Number Monster's to clear the level. Finish near the best possible number for 3 stars.", 'Spend coins on new Buddies, and pick Easy, Medium or Hard math in Settings.'],
  controls=[('Steer', 'Drag left / right', 'Left / Right arrows or A / D'), ('Pause', 'II button', 'P / Esc'), ('Start', 'Play button', 'Enter / Space')],
  features=['60 levels across 6 colourful worlds', '+ − × ÷ gates where picking the bigger number is the puzzle', 'Quiz doors with quick sums, times tables and dividing', 'Easy, Medium and Hard math levels for ages 5 to adult', 'Number Monster finale, 3-star ratings and coins', '12 cute Buddies to unlock, plus achievements', 'Music and sound effects, and progress saved on your device']),
dict(slug='pirate-isles', name='Pirate Isles', genre='Adventure', color='#1b8fd6',
  tagline='A cartoon pirate sailing adventure: trade cargo between ports, dig up treasure, beat pirate bosses and upgrade your ship.',
  about=['Pirate Isles is a top-down pirate sailing adventure for phones and desktop browsers. You captain a little sloop in a bright island sea with four harbour towns (Coral Bay, Palm Harbor, Frost Point and Sunset Town) and eight wild islands, from palm-covered Turtle Isle to spooky Skull Rock.', 'A 12-mission story teaches you to sail, then sends you on cargo runs, treasure hunts and pirate patrols, and ends with two boss battles against Captain Redbeard and Admiral Blackfin. After that, every port has fresh contracts. Cannons fire automatically and the battles are cartoon-style: beaten pirates wave a white flag and sail off to sulk. Spend your gold on hull, sail, cannon and cargo upgrades, and buy bigger ships as your rank grows.'],
  how=['Drag anywhere on the screen and your ship turns and sails toward your finger. Drag further to sail faster. On a keyboard, use WASD or the arrow keys.', 'Your cannons fire by themselves at the nearest pirate ship in range. Keep moving to dodge their cannonballs.', 'Follow the yellow arrow and the minimap to your current mission.', "Sail slowly into a harbour's anchor ring and tap Dock (or press E) to pick missions, repair and visit the shipyard.", 'For cargo missions, dock to load the crates, then dock at the destination port to deliver them.', 'Your ship slowly repairs itself when you are out of battle. If it is wrecked, you restart at the last port you docked at.'],
  controls=[('Steer and sail', 'Drag anywhere', 'WASD / arrow keys'), ('Fire cannons', 'Automatic', 'Automatic'), ('Dock at a port', 'Dock button', 'E / Enter'), ('Pause', 'II button', 'P / Esc')],
  features=['A big island sea with 4 harbour towns and 8 wild islands', '12 story missions plus endless contracts: cargo, treasure, salvage and pirate bounties', 'Two boss battles: Captain Redbeard and Admiral Blackfin', 'Auto-firing cartoon cannons with splashes, smoke and white-flag surrenders', 'Upgrade the hull, sails, cannons and cargo hold, and unlock the Brigantine and Galleon', 'Ranks, XP, achievements, a minimap and an objective arrow', 'Sea-shanty music and sound effects, and progress saved on your device']),
dict(slug='sunny-acres', name='Sunny Acres', genre='Simulation', color='#7ccf4f',
  tagline='A cozy farm game: plant and harvest crops, care for cute animals, bake treats and fill truck orders.',
  about=['Sunny Acres is a relaxing farm game for phones and desktop browsers, made for kids and grown-ups. Start with six little fields and a handful of coins, plant wheat and corn, and grow your farm into a busy countryside business with 20 fields, a chicken coop, a cow pasture, a sheep meadow, a bakery, a dairy, a kitchen and a loom.', 'Planting and harvesting are quick and satisfying: pick a seed once, then swipe across as many fields as you like. Animals need feeding from your own crops, and buildings turn crops, eggs, milk and wool into goodies worth much more. Villagers post orders on the truck board, and every delivery earns coins and XP. Progress is saved on your device, and crops keep growing while you are away.'],
  how=['Tap an empty field and choose a seed. Keep your finger down and swipe over more empty fields to plant the same seed.', 'Crops bounce and sparkle when they are ready. Tap or swipe over them to harvest. Each field gives 2 crops.', 'Tap an animal pen to feed it (chickens eat wheat, cows eat corn and sheep eat carrots), then tap again later to collect eggs, milk or wool.', 'Tap a building such as the Bakery to make goodies from your crops and animal products, and tap it again to collect them.', 'Open Orders to send the truck with what villagers ask for. Skip an order you do not like and a new one arrives.', 'Drag to look around the farm. Use the Barn to sell extra items and the Shop to buy fields, a bigger barn and more animals.'],
  controls=[('Plant / harvest', 'Tap or swipe over fields', 'Click or drag over fields'), ('Look around', 'Drag the farm', 'Drag, mouse wheel to zoom'), ('Orders, barn, shop', 'Bottom buttons', 'Click the buttons'), ('Menu', 'II button', 'Click II')],
  features=['6 crops, 3 kinds of animals and 4 production buildings', '11 goodies to make, from bread and cheese to pumpkin pie and sweaters', 'Truck orders from friendly villagers, with coins and XP rewards', 'Swipe to plant and harvest lots of fields at once', 'Level up to unlock new crops, animals, buildings and recipes', 'Buy up to 20 fields, extra animals and a bigger barn', 'Gentle music and sounds, offline growth and progress saved on your device']),
dict(slug='skyfire-squadron', name='Skyfire Squadron', genre='Shooter', color='#2f8fe0',
  tagline='A cartoony airplane shooter: auto-fire at enemy planes and bomb ships, subs and island guns across 32 missions.',
  about=['Skyfire Squadron is a free cartoon airplane shooter. Your plane fires automatically while you steer through waves of enemy fighters and drop bombs on battleships, carriers, submarines and island guns.', 'There are 32 missions across sunny seas, palm isles, frosty fjords and a thunder night, each area ending with a giant multi-part boss. Unlock 5 planes, upgrade them and recruit wingmen. Progress is saved on your device.'],
  how=['Tap Play and pick a mission.', 'Drag anywhere to fly your plane. Your guns fire automatically.', 'Dodge enemy bullets and shoot down planes.', 'Line up over ships, subs and island guns to bomb them.', 'Grab power-ups, then beat the boss at the end of the area.', 'Spend coins on upgrades, new planes and wingmen.'],
  controls=[('Fly', 'Drag anywhere', 'Mouse drag, or arrow keys / WASD'), ('Fire', 'Automatic', 'Automatic'), ('Drop a bomb', 'BOMB button', 'B key'), ('Mega attack', 'Mega button', 'Space'), ('Pause', 'II button', 'P or Esc')],
  features=['32 missions in 4 areas', 'Giant multi-part bosses', '5 planes to unlock and upgrade', 'Wingmen to recruit', 'Bombs for ships, submarines and island guns', 'Progress saved on your device']),
dict(slug='bolt-brigade', name='Bolt Brigade', genre='Shooter', color='#f59e0b',
  tagline='A family-friendly cover shooter: pop out to blast wind-up toy robots, duck to reload. 35 missions, 5 bosses.',
  about=['Bolt Brigade is a free, family-friendly cover shooter. The enemies are wind-up toy robots that go CLANK, not people, and you fight them from behind crates and walls.', 'Play 35 missions across 5 stages, each with a boss, and upgrade your blasters with the coins you collect. Progress is saved on your device.'],
  how=['Tap Play and choose a mission.', 'Hold the screen to pop out of cover and auto-fire.', 'Aim by moving your finger or mouse over the robots.', 'Let go to duck behind cover and reload.', 'Use the EMP button to stun lots of robots at once.', 'Clear every wave, beat the boss and upgrade your blasters.'],
  controls=[('Pop out & fire', 'Hold the screen', 'Hold the mouse button or Space'), ('Aim', 'Move your finger', 'Move the mouse'), ('Duck & reload', 'Let go', 'Release'), ('EMP', 'EMP button', 'E key'), ('Pause', 'II button', 'Esc')],
  features=['35 missions across 5 stages', '5 boss robots', 'Blaster upgrades', 'Simple hold-to-shoot, let-go-to-hide controls', 'Family-friendly toy robot enemies', 'Progress saved on your device']),
dict(slug='critter-keep-rescue', name='Critter Keep Rescue', genre='Adventure', color='#7fd0f0',
  tagline='Sneak, rescue and collect 30 cute critters across 36 levels.',
  about=['Critter Keep Rescue is a free kids game that mixes gentle stealth with critter collecting. Your critters earn coins in a cozy keep, and cheeky raccoon bandits keep borrowing them.', 'Sneak through 36 rescue levels to bring them home, hatch eggs, merge for rarer critters and defend your keep.'],
  how=['Tap Rescue to start a level.', "Move your keeper and stay out of the bandits' sight.", 'Reach the critters and lead them home.', 'Hatch eggs and merge critters in your keep.', 'Build fences, a bell and a guard puppy, and tap raiding bandits to chase them off.'],
  controls=[('Move', 'Drag / tap', 'Arrow keys or WASD, or click'), ('Keep actions', 'Tap the buttons', 'Click the buttons')],
  features=['36 stealth rescue levels', '30 cute critters to collect', 'Hatch and merge', 'Keep defences and raids', 'Kid-friendly, progress saved on your device']),
dict(slug='beat-buddies', name='Beat Buddies', genre='Music', color='#7b4dff',
  tagline='Drag 25 cute singing buddies onto the stage and make your own song.',
  about=['Beat Buddies is a free music game for kids. 25 buddies each sing, drum or beatbox a loop that always stays in time, so every mix sounds good.', 'Find secret combos for special animations, record your song and share it with a link.'],
  how=['Drag a buddy from the tray onto the stage to add its sound.', 'Drag a buddy off the stage to remove it.', 'Try different mixes of beats, bass, melody, chords and voices.', 'Discover secret combos.', 'Record your mix and share the link.'],
  controls=[('Add / remove a buddy', 'Drag', 'Drag with the mouse'), ('Record / play / share', 'Top buttons', 'Click the buttons')],
  features=['25 singing, drumming and beatboxing buddies', 'Loops always in time', 'Secret combos', 'Record and share songs with a link', 'Kid-friendly, works offline once loaded']),
dict(slug='silly-sprout-garden', name='Silly Sprout Garden', genre='Kids', color='#ff9ad5',
  tagline='Plant magic seeds and grow 34 silly creature-plants in a cozy garden game for kids.',
  about=['Silly Sprout Garden is a free garden game for kids. Every magic seed grows into a funny creature-plant, from the Cactus Penguin to the Banana Shark, and there are 34 to collect.', 'Water your plots, harvest, sell and buy new seeds. Special weather brings rare golden, rainbow and glowing mutations to fill your collection book. Progress saves on your device.'],
  how=['Tap an empty plot to plant a seed.', 'Water your sprouts and wait for them to grow.', 'Harvest ready plants and sell them for coins.', 'Buy new seeds to discover more creatures.', 'Watch for special weather to catch rare mutations.'],
  controls=[('Plant / water / harvest', 'Tap a plot', 'Click a plot'), ('Menus', 'Tap the buttons', 'Click the buttons')],
  features=['34 silly creature-plants to collect', 'Golden, rainbow and glowing mutations', 'Changing weather', 'Collection book', 'Kid-friendly, no reading needed to play', 'Progress saved on your device']),
dict(slug='betta-bestie', name='Betta Bestie', genre='Pets', color='#3b82f6',
  tagline='Feed, play and watch TV with your own pet betta fish.',
  about='Betta Bestie is a free, kid-friendly virtual pet game. Your betta never gets hurt: if you are away she just feels a little sad until you come back. Feed her every day to grow your streak and open a daily gift.',
  how=['Feed her daily: tap Feed, then tap the water to drop pellets. Stop when she says she is full.', 'Tap Clean to rub away algae and use Water for a fresh water change.', 'Tap her to say hi; drag your finger and she follows.', 'Play five mini-games to earn coins and XP.', 'Spend coins in the Shop on decor, plants, gravel, TV channels and cushions. Level up to unlock new colours.'],
  controls=[('Feed, pet, pop, jump', 'Tap', 'Click'), ('Lead her, wipe algae', 'Drag', 'Drag')],
  features=['A gorgeous animated betta in 10 colours', 'Cosy room with a blue sofa, TV cartoons and real day/night', '5 mini-games plus TV time', 'Daily streak, daily gift, levels and 19 achievements', 'Free to play, saves on your device']),
dict(slug='kedim-laundry-shop', name='Kedim Laundry Shop', genre='Simulation', color='#2a9fc9',
  tagline='A cosy laundry shop game: wash, dry and fold for a queue of cat customers, keep them happy and grow the shop over 30 days.',
  about=['Kedim Laundry Shop is a free laundry shop game. Kedim, a black cat in a pink polka-dot headscarf and a blue apron, runs a little neighbourhood laundry, and cat customers queue at the counter with a basket of clothes and a patience heart.', 'Move every basket from washer to dryer to folding table and hand it back before the heart runs out. Happy customers tip more, and serving people close together builds a combo. There are 30 days with three stars each, new twists like stains, lost socks, express customers, ironing and big baskets, and a Shop full of faster machines, comfy extras and decorations.'],
  how=['Tap a customer at the counter to put their clothes in a free washer.', 'When a machine shows a green tick, tap it: washers send clothes to a dryer, dryers send them to the folding table.', 'Tap the folding table to fold each piece. The customer pays when the pile is done.', 'Keep an eye on the patience hearts, and empty finished dryers before the clothes get wrinkly.', 'Fill the coin bar for up to three stars, then spend coins in the Shop.'],
  controls=[('Take a basket', 'Tap the customer', 'Click the customer'), ('Move a finished load', 'Tap the machine', 'Click the machine'), ('Fold or iron', 'Tap the table or board', 'Click it'), ('Pause', 'Pause button', 'Pause button')],
  features=['30 days with up to three stars each', 'New twists: stains, lost socks, express customers, ironing and big baskets', 'Eight upgrades, from extra dryers to a snack corner', 'Seven decorations for the shop', 'Daily gift with a 7-day streak', 'Light sound effects only, progress saved on your device']),
dict(slug='kedims-brain-doodles', name="Kedim's Brain Doodles", genre='Puzzle', color='#ff8a3d',
  tagline='Tricky doodle brain teasers with Kedim the cat: tap, drag, draw and trace your way through 40 puzzles set in Malaysia.',
  about=["Kedim's Brain Doodles is a free brain teaser game with Kedim, the orange cat. Every level is one tricky doodle picture set in a Malaysian place, such as a mamak stall, a kampung, the beach at night, a kitchen or a Hari Raya evening, with a short question at the top.", 'There are 40 puzzles in 4 packs, and each pack teaches a new trick: tap the hidden answer, drag things around the picture, draw the missing part with your finger, and trace a whole picture in one line without lifting. Each puzzle takes under a minute, gives up to 3 stars, and the read-aloud hint is always free.'],
  how=['Read the question at the top of the picture. The speaker button reads it aloud.', 'Look closely: the answer is often hiding, and the obvious one is usually wrong.', 'Tap, drag, draw or trace, depending on the pack.', 'Tap Hint for a free hint, and tap again to see where to look.', 'Solve with no wrong tries for 3 stars. Finish 7 levels in a pack to open the next one.'],
  controls=[('Answer', 'Tap', 'Click'), ('Move or draw', 'Drag with your finger', 'Drag with the mouse'), ('Hint / read aloud', 'Hint and speaker buttons', 'Click the buttons')],
  features=['40 trick-picture puzzles in 4 packs: Look Closely, Move It!, Draw It In and One Line', 'Malaysian scenes drawn like doodles', 'Free hints read aloud, and a read-aloud button for every question', 'Up to 3 stars per puzzle, 120 in total', 'No timers, kid-friendly, sound effects only', 'Progress saved on your device']),
dict(slug='kedai-tile-trip', name='Kedai Tile Trip', genre='Puzzle', color='#3ec7a0',
  tagline='A calm triple tile match puzzle: tap clay tiles of kuih, wau and batik into your tray, clear three alike and fill the Kedai Collection.',
  about=['Kedai Tile Trip is a free triple tile matching puzzle with Kedim the orange cat. Each level is a pile of chunky clay tiles showing kuih, wau kites, batik patterns and Raya treats, and a wooden tray with seven slots waits below.', 'Tap tiles into the tray: three of the same clear away. Clear the whole pile before the tray fills up. There are 36 levels with covered and padlocked tiles, free Undo, Shuffle and Send back helpers in every level, a timed Challenge mode and a Kedai Collection album of 24 items with fun facts.'],
  how=['Tap a free, bright tile on the pile to move it into the tray.', 'Three of the same tile in the tray clear away.', 'Clear the whole pile before the seven slots fill up.', 'Darker tiles are covered: clear the tiles on top to free them. Padlocks open after a set number of matches.', 'Use Undo, Shuffle or Send back when you are stuck. No helpers means 3 stars.'],
  controls=[('Pick a tile', 'Tap', 'Click'), ('Helpers', 'Undo, Shuffle, Send back buttons', 'Click the buttons'), ('Pause', 'Pause button', 'Pause button')],
  features=['36 hand-built levels with layers and padlocked tiles', 'Free Undo, Shuffle and Send back in every level', 'Levels 1 to 5 cannot be lost', 'Relax mode with no timer, plus a timed Challenge mode', 'Kedai Collection album: 24 kuih, wau, batik and Raya items with facts', 'Sound effects only, progress saved on your device']),
dict(slug='kedims-merge-masak', name="Kedim's Merge Masak", genre='Puzzle', color='#ff8a3d',
  tagline='A cosy merge cooking game: merge ingredients into festive dishes and serve guests at Hari Raya, Chinese New Year and Deepavali open houses.',
  about=["Kedim's Merge Masak is a free merge cooking game. Kedim the orange cat, in a chef's hat, runs an open house stall, and cat guests come by with a bubble showing the dish they want.", 'Tap baskets and pots for ingredients and merge two of the same into a better dish: palm leaves become ketupat, flour becomes tart nenas, and blossoms become a lucky hamper. Serve 15 guests to open the next festival, spend coins on five decorations for each stall, and collect every dish in the Recipe Book. There is no energy and no timer.'],
  how=['Tap a basket or pot on the board to get an ingredient.', 'Drag an item onto another of the same kind to cook the next dish.', 'Tap a guest bubble, or drag the dish onto it, to serve.', 'Spend coins on decorations for the stall.', 'Serve 15 guests to open the next festival. Drag spare dishes to the Bin.'],
  controls=[('Get an ingredient', 'Tap a basket or pot', 'Click it'), ('Merge', 'Drag one item onto a matching one', 'Drag with the mouse'), ('Serve', 'Tap the bubble or drag the dish onto it', 'Click or drag')],
  features=['Three festivals: Hari Raya, Chinese New Year and Deepavali', 'Six recipe chains of five dishes each', 'Five stall decorations per festival', 'Recipe Book with a fact for every dish', 'No energy bar, no timer, kid-friendly', 'Sound effects only, progress saved on your device']),
dict(slug='penguin-sled-rush', name='Penguin Sled Rush', genre='Racing', color='#1f7fe0',
  tagline='A 3D sledding race: beat three rival penguins on three snowy courses, hit boost pads, fly off ramps, race your ghost and grab golden fish.',
  about=['Penguin Sled Rush is a 3D sledding race for phones, tablets and computers. Pip the penguin, in a red knit hat and a teal and gold scarf, rides a red wooden sled down the Snowpeak Harbour run: a starting village, snowy pine slopes, a frozen canal under stone bridges, a lantern village with bunting and a last pine run to the finish arch.', 'Your sled goes forward by itself, so the run is all about steering. Blue boost pads give a burst of speed, ramps launch you into the air for style points, and logs and fences have to be hopped. Snowmen and ice blocks slow you down if you bump them. Golden fish are worth points, a fast finish adds a time bonus, and a good score earns up to three stars.', 'Three rival penguins, Pebble, Juniper and Biscuit, race the same run, and your place from 1st to 4th shows live. Stars unlock two more courses: Aurora Night Run under the northern lights and Frozen Waterfall, a golden-hour ice canyon. Each course keeps a ghost of your fastest run, three daily goals pay out bonus fish, and fish buy sled colours, beanies and scarves. They change only the look, never the speed.'],
  how=['Your sled speeds up by itself. Drag left or right anywhere on the screen to steer.', 'Swipe up or tap JUMP to hop over logs and fences.', 'Ride over blue boost pads for a burst of speed.', 'Line up with a ramp for big air: the longer you fly, the more style points you score.', 'Steer around snowmen and ice blocks, grab golden fish and reach the finish arch as fast as you can.'],
  controls=[('Steer', 'Drag left or right', 'Arrow keys or A / D'), ('Hop', 'Swipe up or tap JUMP', 'Space, Up arrow or W'), ('Pause', 'Pause button', 'Esc or P')],
  features=['Three named AI rivals, Pebble, Juniper and Biscuit, with your place shown live', 'Three 3D courses: Snowpeak Harbour, Aurora Night Run and Frozen Waterfall, unlocked with stars', 'A ghost of your fastest run on each course, which you can turn off', 'Three daily goals that pay out bonus fish', 'A fish shop for sled colours, beanies and scarves (looks only, never speed)', 'Boost pads, ramps, big kickers, style points for air time and a time bonus', 'Graphics settings and automatic quality for older phones', 'Progress saved on your device']),
dict(slug='neon-nitro', name='Neon Nitro', genre='Racing', color='#ff3bd0',
  tagline='A bright street racing game: weave through traffic, drift, hit nitro and outrun the patrol across 18 events.',
  about=['Neon Nitro is a street racing game for phones, tablets and computers with chunky, bright cartoon cars. Race through Neon City under a pink sunset sky, over sunny highway hills and along a coast road by the ocean.', 'The career has 18 events in three districts: sprints against rival racers, near-miss score rushes, time attacks, patrol escapes and a boss duel at the end of each district. Win stars to open new districts and six cars, from the little Spark to the Zaib Hyper Z, and upgrade engine, nitro and handling in the garage.'],
  how=['Your car speeds up by itself. Hold the left or right side of the screen to steer between lanes.', 'Pass traffic as closely as you dare for Near Miss combos. Touching a car ends the combo.', 'Hold DRIFT while steering to slide through bends and fill your nitro, then press NITRO for a burst of speed.', 'In Patrol Escape, keep your speed up and weave through traffic so patrol cars cannot box you in.', 'Win stars to open new events, districts and cars, and spend coins in the Garage.'],
  controls=[('Steer', 'Hold left / right side (or tilt)', 'Arrow keys or A / D'), ('Nitro', 'NITRO button', 'Space'), ('Drift and brake', 'DRIFT button', 'Down arrow or Shift'), ('Pause', 'Pause button', 'Esc')],
  features=['18 career events in 3 districts', 'Sprints, time attacks, near-miss rushes, patrol escapes and boss races', '6 cars with engine, nitro and handling upgrades', 'Paint colours and underglow', 'Touch or tilt steering', 'Graphics settings for older phones', 'Progress saved on your device']),
dict(slug='burger-rush', name='Burger Rush', genre='Cooking', color='#ff8a3a',
  tagline='A burger cooking rush: grill, stack and serve hungry animal customers before their patience runs out.',
  about=['Burger Rush is a burger cooking and time-management game. Run a busy little diner for a queue of cute animal customers. Each one shows an order ticket with the bun, patty, cheese, toppings and sauce they want, built in a set order.', 'Grill patties to perfection, stack every burger by the ticket and serve before the heart bar runs out. From day 3 some customers add fries and from day 5 a juice. Earn up to three stars a day and spend your coins on a hotter grill, more grill space, decorations and new ingredients.'],
  how=['Tap a patty in the fridge to put it on the grill.', 'Tap the bun, then tap the patty when its cooking bar reaches the green zone for a perfect patty.', 'Tap the rest of the parts in the order the ticket shows. The burger is served when the last part is on.', 'Make fries and juice when customers order them, and send them out with the burger.', 'Fill the coin bar for up to three stars, then spend coins in the shop.'],
  controls=[('Grill, stack and serve', 'Tap', 'Click'), ('Switch to another customer', 'Tap the customer', 'Click the customer'), ('Clear the plate', 'Bin button', 'Click the bin')],
  features=['Burgers with 4 patties, cheeses, toppings and sauces', 'Fries and juice side orders', '12 animal customers with patience bars', 'Tips for speed, perfect cooking and accuracy', 'Kitchen upgrades, decorations and new ingredients', 'Days you can replay for three stars', 'Progress saved on your device']),
dict(slug='mamak-mart', name='Mamak Mart', genre='Shop', color='#e2384d',
  tagline='Run your own 3D Malaysian mamak shop with one thumb: make teh tarik, roti canai and nasi lemak, serve hungry customers and grow the shop with tables, food and helpers.',
  about=['Mamak Mart is a shop game set in a Malaysian mamak. You walk around your own little 3D shop with one thumb, stand at the counters to make food, carry it to hungry customers and pick up the coins they leave.', 'Start with one teh tarik counter and two tables, then open roti canai, nasi lemak, chocolate malt ais, mee goreng, murtabak and cendol, more tables, four helpers, a cashier and upgrades. Each day runs from early morning to late at night, with a breakfast rush and an after-Maghrib rush.'],
  how=['Put your thumb anywhere and slide to walk. Let go to stop.', 'Stand on the yellow mat by a counter to make food. It piles up in your hands.', 'Walk next to a customer to serve the food in their bubble.', 'Walk next to a table to pick up the coins when they finish eating.', 'Stand still on a green coin circle to pay for new tables, new food, helpers and upgrades.'],
  controls=[('Walk', 'Slide your thumb anywhere', 'Arrow keys or W A S D'), ('Make, serve and collect', 'Walk to the counter, customer or table', 'Walk to the counter, customer or table'), ('Pause', 'Tap the pause button', 'Click the pause button or press P')],
  features=['A 3D mamak shop you walk around in', '7 foods from teh tarik to murtabak', '12 tables, 4 helpers and a cashier to open', 'Breakfast and after-Maghrib rushes every day', 'Tips for quick service', 'Upgrades for carrying, walking and cooking', 'Progress saved on your device']),
dict(slug='raya-style-studio', name='Raya Style Studio', genre='Dress up', color='#0d4a3a',
  tagline='A cheerful Hari Raya dress-up game: style Aisyah and Safwan in baju kurung, baju Melayu, songket and sedondon colours, meet your family\'s Raya wishes and snap the photo.',
  about=['Raya Style Studio is a dress-up game for Hari Raya. You get Aisyah and her little brother Safwan ready for Raya morning, the open house and the big family photo, choosing their styles, colours, patterns, things to hold and a Raya place for the picture.', 'Family members like Mak, Ayah, Nenek and Atuk send 24 Raya requests, each with three wishes. Every wish you meet is a star, and stars open new styles, colours, patterns and places. In the Free Studio you can dress them any way you like and keep 12 photos in your album.'],
  how=['Tap Aisyah or Safwan to choose who to dress.', 'Pick a tab like Style, Baju or Sampin, then tap a colour or a pattern.', 'Open a Raya request and read the three wishes. Each wish you meet gives one star.', 'Tap Photo when you are happy to see your stars.', 'Use the stars to open new styles, colours, patterns and places, and the next set of requests.'],
  controls=[('Choose who to dress', 'Tap Aisyah or Safwan', 'Click Aisyah or Safwan'), ('Change clothes', 'Tap a tab, then a colour, pattern or style', 'Click a tab, then a colour, pattern or style'), ('Take the photo', 'Tap Photo', 'Click Photo')],
  features=['24 Raya requests in 3 chapters: Raya Morning, Open House and Family Photo', '8 Raya styles, from baju kurung and kebaya labuh to cekak musang and tengkolok', '22 colours and 8 patterns, including songket, batik and pucuk rebung', '6 Raya places for the photo, a kitten and things to hold', 'Free Studio with a Surprise button and a 12-photo album', 'Save any photo as a picture on your phone', 'Up to 72 stars to collect', 'Progress saved on your device']),
dict(slug='pasar-malam-sort', name='Pasar Malam Sort', genre='Puzzle', color='#ff6fb0',
  tagline='A calm sorting puzzle at a cosy Malaysian night market: move satay, kuih and ais kacang between the stalls and sell three of a kind to clear 60 levels.',
  about=['Pasar Malam Sort is a calm sorting puzzle set in a Malaysian night market. Every stall is full of mixed-up snacks like satay, kuih lapis, onde-onde and ais kacang, and three of the same snack side by side on one stall are sold.', 'There are 60 levels in three markets: the Pasar Malam, the Ramadan Bazaar and the Lantern Walk. There is no timer, Undo is free and a Hint is always there, and every new snack you sell goes into your snack book.'],
  how=['Tap a snack to pick it up, then tap a stall with an empty space to put it there. You can also drag it.', 'Put three of the same snack side by side on one stall to sell them.', 'When the front of a stall is empty, the snacks waiting at the back move forward.', 'A food cover lifts after you sell the number of sets of three shown on it.', 'Sell every snack to clear the level. Fewer moves give more stars.'],
  controls=[('Move a snack', 'Tap the snack, then tap a stall, or drag', 'Click the snack, then click a stall, or drag'), ('Undo or get a hint', 'Tap Undo or Hint', 'Click Undo or Hint')],
  features=['60 levels in 3 markets: Pasar Malam, Ramadan Bazaar and Lantern Walk', 'A snack book of Malaysian treats to fill as you play', 'Food covers that lift as you sell', 'Free Undo and Hint, no timer', 'Optional Hard mode with a timer', 'Up to three stars on every level', 'Progress saved on your device']),
dict(slug='kedim-blocks', name='Kedim Blocks', genre='Puzzle', color='#ff9d3c',
  tagline='A calm block puzzle with Kedim the cat: place clay blocks, pop full lines, catch fish in 40 Adventure levels and play a new Daily board every day.',
  about=['Kedim Blocks is a block puzzle you can learn in seconds. Drag three clay blocks at a time onto an 8 by 8 board. Fill a whole row or column and it pops away with a happy meow from Kedim, the orange cat.', 'There are three ways to play: Endless for your best score, a new Daily picture board every day with a day streak, and a 40 level Adventure where you pop lines to catch fish or reach a target score. The first Adventure levels are gentle enough for young children, and the last ones need real planning. Batik and Kuih block skins are earned just by playing.'],
  how=['Drag one of the three blocks at the bottom onto the board and let go where it fits.', 'Fill a whole row or column to pop it and score points. Popping several lines at once gives a bonus.', 'Pop lines on moves close together to build a combo for even more points.', 'In Adventure fish levels, pop the rows and columns that hold fish to catch them.', 'The game ends when none of your blocks fit, so keep room for the big shapes.'],
  controls=[('Move a block', 'Drag with your finger', 'Drag with the mouse'), ('Pause', 'Tap the pause button', 'Click the pause button')],
  features=['Endless, Daily and Adventure modes', '40 Adventure levels with fish and score goals', 'A new Daily picture board every day, with a day streak', 'Combos, multi-line bonuses and an all clear bonus', 'Batik and Kuih block skins, earned by playing', 'Gentle early levels with a helping paw for young players', 'Progress and best scores saved on your device']),
dict(slug='find-kedim', name='Find Kedim!', genre='Hidden object', color='#f4a340',
  tagline='A calm hidden cat game: zoom into 15 busy hand drawn Malaysian scenes and tap every cat hiding in them.',
  about=['Find Kedim! is a hidden object game where every hidden object is a cat. Kedim the orange cat and lots of friends hide in big, busy hand drawn pictures of a kampung, a beach, a KL street, a wet market and a mosque courtyard.', 'There are 15 pictures: each place in daytime, afternoon and evening light. The first picture has 10 easy cats and the last has 36, some peeking out from behind things and a few in coats that blend in. Hints never run out, every finished picture gives a sticker, and a timed mode opens for each picture you finish.'],
  how=['Pinch with two fingers or use the plus and minus buttons to zoom in and out.', 'Drag to look around the picture.', 'Tap every cat you see. The counter at the top shows how many are left.', 'Stuck? Tap the glowing magnifier and the picture moves to a cat you have not found yet.', 'Finish a picture to earn a sticker, then try it again against the clock.'],
  controls=[('Find a cat', 'Tap', 'Click'), ('Look around', 'Drag with one finger', 'Drag with the mouse'), ('Zoom', 'Pinch, or the + and − buttons', 'Mouse wheel, or the + and − buttons'), ('Hint', 'Tap the magnifier', 'Click the magnifier')],
  features=['15 hand drawn pictures of 5 Malaysian places', 'From 10 cats in the first picture to 36 in the last', 'Day, afternoon and evening versions of every place', 'Unlimited hints', 'A timed mode for every finished picture', '20 stickers to collect, including 5 golden ones', 'No losing in the normal game, progress saved after every cat']),
dict(slug='noor-quest', name='Noor Quest', genre='Learning', color='#2a9d8f',
  tagline='A gentle Islamic learning game for kids: Arabic letters, short surahs, wudu, salah, the five pillars, manners and stories of the Prophets.',
  about=['Noor Quest is a calm Islamic learning game for young children. Huda and Sami guide your child across Noor Island, a map of seven lands, and every land is a short round with no timer and no losing.', 'Trace all 28 Arabic letters, put the steps of wudu and salah in order, match the five pillars, choose kind answers in Kind Village, hear the stories of Prophets Nuh, Yunus and Ibrahim (peace be upon them) told with scenery and animals only, and build Al-Faatihah, Al-Ikhlaas, Al-Falaq and An-Naas word by word. The Quran text is checked against quran.com, and the Parents panel explains how everything was prepared.'],
  how=['Tap a land on the map of Noor Island, then pick a round. The glowing land is a good next stop.', 'Letter Garden: trace each letter with your finger, then pop the bubble with the letter that is named.', 'Wudu Fountain and Prayer Hall: drag or tap the picture cards into the right order.', 'Five Palms Oasis: tap a picture, then its name. Kind Village: choose the kind and polite answer.', 'Quran Hill: tap the words of each verse in order, starting from the right. Finish rounds to earn stickers for My Room.'],
  controls=[('Choose, match and answer', 'Tap', 'Click'), ('Trace letters, move cards and stickers', 'Drag with your finger', 'Drag with the mouse'), ('Read the question aloud', '🔊 button', 'Click 🔊')],
  features=['7 lands and 23 short rounds', 'All 28 Arabic letters to trace', '4 short surahs, checked against quran.com', 'Stories of the Prophets with no pictures of any Prophet', 'Wudu, salah, the five pillars and good manners', 'Stickers to decorate My Room', 'A Parents panel explaining how the content was prepared', 'No timers, no losing, progress saved on your device']),
dict(slug="juicy-merge", name="Juicy Merge", genre="Puzzle", color="#ff6b4a",
  tagline="A juicy fruit merge physics puzzle: drop, merge and chain fruits all the way up to the Watermelon.",
  about=["Juicy Merge is a fruit merge physics puzzle for phones and desktop browsers. You drop fruits into a glass jar, and when two of the same fruit touch they squish together into the next size up: Blueberry, Cherry, Lime, Plum, Lemon, Orange, Apple, Peach, Coconut, Pineapple and finally the Watermelon. Merge two Watermelons for a Juice Jackpot.",
         "Fruits roll, stack and settle with bouncy, realistic physics, and every merge bursts with juice splashes, sparkles and squash-and-stretch. Quick merges in a row build combo chains for bonus points. Play endless Classic, race the clock in Timed mode, or try the Daily Challenge, where everyone gets the same fruit order and a daily goal. Earn coins to unlock themed jars, fruit skins and power-ups."],
  how=["Drag left or right (or move the mouse) to aim the fruit above the jar, then let go (or click) to drop it.",
       "When two of the same fruit touch, they merge into the next fruit up. The Next box shows which fruit comes after this one.",
       "Merge several times within a moment of each other to build a combo chain. Each step raises your score multiplier, up to x4.",
       "Keep the pile below the red line. If a fruit rests above it for 3 seconds, the jar overflows and the game ends.",
       "Use power-ups when you are stuck: Shake stirs the whole jar, Pop removes one fruit, and Upgrade grows a fruit by one size.",
       "Timed mode lasts 90 seconds, and Orange or bigger merges add time. The Daily Challenge pays a coin reward when you hit its goal."],
  controls=[("Aim","Drag","Left / Right or A / D, or move the mouse"),("Drop","Release","Space, Down or Enter, or click"),
            ("Power-ups","Shake, Pop and Upgrade buttons","1 / 2 / 3, then Left / Right and Enter to pick a fruit"),("Pause","II button","P / Esc")],
  features=["11 fruit sizes with cute faces, from Blueberry to Watermelon",
            "Stable, satisfying fruit physics with rolling, stacking and no jitter",
            "Juicy merge effects, combo chains and a Juice Jackpot",
            "Next-fruit preview, aim guide and a red line with a 3-second grace timer",
            "Classic, Timed and Daily Challenge modes",
            "Shake, Pop and Upgrade power-ups",
            "6 themed jars and 5 fruit skins to unlock with coins, plus 19 achievements",
            "Music and sound effects, and progress saved on your device"]),
dict(slug="zaib-city", name="Zaib City", genre="Simulation", color="#ffb21f",
  tagline="A family-friendly 3D open-world city adventure: borrow cars, help the city with jobs, race, stunt and explore.",
  about=["Zaib City is a family-friendly 3D open-world city game for phones and desktop browsers. The bright low-poly city has a downtown of glass towers, a leafy suburb, a sunny beach with a boardwalk pier and a harbour, an industrial zone, a big park with a lake, a highway loop and Sunset Hill with stunt ramps. Time flows from sunrise to starry night, and the weather changes between sunshine, clouds, rain and fog.",
         "Everyone in Zaib City is friendly. Walk up to any parked car or any car in traffic: the driver politely stops, steps out, waves and lends it to you. Traffic follows the roads and the traffic lights, pedestrians stroll the sidewalks and jump aside, and bumps are always harmless and funny. Instead of a wanted level you build Reputation by driving nicely, waiting at red lights and helping people.",
         "Earn cash and XP with taxi fares, pizza and parcel deliveries, ambulance runs to the hospital, fire truck call-outs with a water cannon, police speed patrols where you bump speeders to pull them over, street races, time trials, parking challenges, a bus route and stunt shows. A 22-mission story with friendly characters unlocks new districts. Spend your cash on 14 cars at the dealership, paint and upgrades at the garage, and homes that work as save points."],
  how=["On foot, drag the left side of the screen to walk (push further to run) and tap JUMP. Drag the right side to look around.",
       "Tap ENTER next to any car to get in. Traffic drivers stop, hop out and wave. Tap EXIT to get out.",
       "Drive with the left and right arrows, GAS and BRAKE (hold BRAKE to reverse). Hold DRIFT while turning to slide, and press NITRO for a boost. Tilt or stick steering is in Settings.",
       "Follow the pink GPS line on the minimap. Gold ★ markers are story missions and coloured beams are jobs. Drive into a marker and tap the button that appears.",
       "Open the phone for jobs, the story list, car delivery, homes, districts, daily challenges and awards. On the big map, tap anywhere to set a waypoint.",
       "Visit Sprocket's Garage to repair, paint and upgrade, Zaib Motors to buy cars, and homes to rest and save. Find the hidden stars and land every stunt jump."],
  controls=[("Walk / run","Left stick","WASD / arrows, Shift to run"),("Jump","JUMP button","Space"),("Enter / exit car","ENTER button","E"),
            ("Steer, gas, brake","Arrow, GAS and BRAKE buttons (or tilt)","A / D, W, S"),("Drift / nitro","DRIFT and NITRO buttons","Space / Shift"),
            ("Horn, siren, water cannon","Horn, siren and SPRAY buttons","H, Q, F"),("Map, phone, pause","Map, phone and pause buttons","M, Tab, P / Esc")],
  features=["A big open city: downtown, suburb, beach and harbour, industrial zone, park, highway loop and a stunt hill",
            "Borrow any car: friendly drivers stop, step out and wave",
            "15 vehicles including a taxi, police cruiser, ambulance, fire engine, bus, motorbike and supercar",
            "Arcade handling with drifting, nitro, jumps, cosmetic damage and garage repairs",
            "11 job types plus a 22-mission story with characters and dialogue",
            "AI traffic with traffic lights, pedestrians who dodge and wave, and Reputation instead of crime",
            "Day/night cycle and weather, minimap with GPS, a full map with waypoints and a phone menu",
            "Cars, paint, upgrades, homes, unlockable districts, daily challenges and achievements, saved on your device"]),
dict(slug='30-floors-up', name='30 Floors Up', genre='Survival', color='#f97316',
  tagline='A kid-friendly day-by-day zombie survival strategy game: ration, barricade and outsmart the goofy Shamblers.',
  about=['30 Floors Up is a survival strategy game for phones and desktop browsers. You are stuck in an apartment on the 30th floor while goofy green Shamblers shuffle around outside. Each day brings a new story card and a few actions, and every choice costs something.', 'Ration your water and food, fortify the door, keep the noise down, trade with your neighbours and plan your escape to the roof. The zombies are silly rather than scary, so it suits younger players too.'],
  how=["Each morning, read the day's card and pick one of its choices. Icons show which supplies each choice changes.", 'Spend your actions for the day: Fortify, Scavenge, Catch rain, Rest, Trade or Craft.', 'Keep an eye on your water, food, health and noise. Noise draws the Shamblers to your door.', 'Tap End day when you are done, and survive day by day until you can escape to the roof.'],
  controls=[('Choose an action', 'Tap a card or button', 'Click'), ('End the day', 'End day button', 'Click')],
  features=['Day-by-day survival with story and event cards', 'Water, food, health and noise to balance', 'Fortify, scavenge, trade and craft', 'Goofy, kid-friendly Shamblers instead of scary zombies', 'Cosy cartoon art, music and sound effects', 'Progress saved on your device']),
dict(slug='rail-rush', name='Rail Rush', genre='Puzzle', color='#2f7a45',
  tagline='A kid-friendly train puzzle game: flip the track switches and get every train to the right station.',
  about=['Rail Rush is a train track switching puzzle for phones and desktop browsers. Colourful trains roll along branching tracks, and you flip the switches so each one reaches the station of the same colour.', 'There are 40 levels across meadows, canyons, snowy peaks and the Bonus Lines world, with 8 collectible engines, track themes and upgrades to unlock as you go.'],
  how=['Watch the trains coming along the track and check their colours.', 'Tap a switch to change which way the track goes.', 'Send each train into the station that matches its colour. A wrong station costs you.', 'Clear every train in the level to win stars, then unlock new engines and upgrades.'],
  controls=[('Flip a switch', 'Tap the switch', 'Click the switch')],
  features=['40 levels across meadows, canyons, snowy peaks and the Bonus Lines world', 'Colour-matching track switching puzzles', '8 collectible engines, track themes and upgrades', 'Bright cartoon art, music and sound effects', 'Progress saved on your device']),
dict(slug='tank-rumble', name='Tank Rumble', genre='Shooter', color='#3b82f6',
  tagline='A kid-friendly toy tank battle game: just drive, your tank fires by itself.',
  about=['Tank Rumble is a cartoon tank action game for phones and desktop browsers. Drive a cute toy tank around a play-mat arena while it fires automatically, popping waves of goofy robots into bolts and stars.', 'Fight through stages that end in big boss bots, pick power perks between waves and upgrade or unlock new tanks in the garage.'],
  how=['Drag anywhere on the screen to drive. Your tank aims and fires by itself.', 'Dodge enemy shots and pick up the bolts and stars that robots drop.', 'Choose a power perk when one is offered to make your tank stronger.', 'Beat the boss bot at the end of each stage, then spend your bolts in the garage.'],
  controls=[('Drive', 'Drag anywhere', 'Drag with the mouse'), ('Fire', 'Automatic', 'Automatic'), ('Pause', 'Pause button', 'Esc')],
  features=['Simple one-finger controls with auto-fire', 'Waves of goofy robots and big boss bots', 'Power perks to pick during each run', 'Garage upgrades and unlockable tanks', 'Cartoon toy-room art, music and sound effects', 'Progress saved on your device']),
dict(slug='corner-office', name='Corner Office', genre='Idle', color='#6366f1',
  tagline='An idle office game: tap, hire funny coworkers and get promoted from Intern all the way to CEO.',
  about=['Corner Office is an idle rank-up game for phones and desktop browsers. Start as an intern at a small desk, tap to work, play quick office tasks and earn coins.', 'Hire funny coworkers to earn for you, reach your performance goals and get promoted up 10 ranks to CEO. Your desk and office get fancier with every promotion.'],
  how=['Tap your desk to work and earn coins.', 'Play quick office tasks such as Coffee Rush, File Frenzy and Inbox Zero for bigger rewards.', 'Hire coworkers and buy upgrades so you earn coins even when you are not tapping.', 'Fill the performance bar to get promoted to the next floor and rank.'],
  controls=[('Work', 'Tap your desk', 'Click your desk'), ('Tasks and office', 'Tasks / Office tabs', 'Click')],
  features=['Climb 10 ranks from Intern to CEO', 'Quick office mini-tasks', 'Hire funny coworkers for idle income', 'Your office grows fancier with every rank', 'Cartoon art, music and sound effects', 'Progress saved on your device']),
dict(slug='dream-room', name='Dream Room', genre='Design', color='#ff7a59',
  tagline='An interior design makeover game: design dream rooms for happy clients, drag every piece into place and see the big reveal.',
  about=['Dream Room is an interior design game for phones and desktop browsers. Fun clients ask you to make over their rooms, and you pick the furniture, colours, rugs, lights and walls, then drag, flip and arrange every piece.', "Match each client's style, colour palette and budget, then watch the big before and after reveal. There are 32 client rooms, a new Daily Brief every day, your own room and sticker scenes to decorate, a Design Journal, a Style Book and a studio to upgrade with the coins you earn."],
  how=["Read the client's brief: their style, colours, budget and must-haves.", 'Tap a glowing + in the room, pick a piece, then pick a colour.', 'Drag a piece to move it. Tap the flip button to turn it, or the bin to take it away.', 'Stay in the client\'s style and colours and keep within the budget for a better score.', 'Tap Done when every spot is filled to see the reveal, your stars and your coins.'],
  controls=[('Place or change a piece', 'Tap a + then a card', 'Click a + then a card'), ('Move a piece', 'Drag it', 'Drag it with the mouse'), ('Zoom in', 'Pinch with two fingers', 'Mouse wheel'), ('Finish the room', 'Done button', 'Click Done')],
  features=['32 client rooms with multi-room homes', 'Drag, flip and arrange every piece', 'A new Daily Brief every day', 'My Room, sticker scenes and a Portfolio', 'Design Journal goals and a Style Book', 'A design studio to upgrade with coins', 'Progress saved on your device']),
dict(slug='boss-town', name='Boss Town Tycoon', genre='Idle', color='#ffb52e',
  tagline='An idle business tycoon game: grow a lemonade stand into an empire of hotels, studios, airlines and space rockets.',
  about=['Boss Town Tycoon is an idle business tycoon game for phones and desktop browsers. Start with a tiny lemonade stand, earn money and open bigger businesses: a tea stall, bakery, pizza place, toy shop, supermarket, grand hotel, movie studio, tech company, airline, space rockets and finally a Galaxy Network in outer space.', 'Hire managers to run your businesses, keep earning while you are away and attract investors. Finish town missions to earn stars and go from Stall Kid to Galaxy Boss, open a free gift every day, tap lucky surprises like the rainbow balloon, and decorate your town. Your town grows on screen as your empire gets bigger.'],
  how=['Tap a business to collect its earnings.', 'Buy more of each business to earn faster and reach milestone bonuses.', 'Hire managers so businesses run by themselves, even while you are offline.', 'Buy upgrades, finish town missions and attract investors to grow even faster.', 'Open the gift van every day to stamp your gift card. Missing a day never resets it.', 'Tap lucky surprises when they appear, like the golden briefcase or the rainbow balloon.', 'Pick a perk on your Investor Board each time a new seat opens. Your investors are never spent.'],
  controls=[('Collect and buy', 'Tap', 'Click'), ('Managers, upgrades, investors, missions and town', 'Bottom tabs', 'Click')],
  features=['16 businesses from lemonade stand to a Galaxy Network', 'Managers and offline earnings', 'Upgrades, town missions and investors', 'Boss Ranks from Stall Kid to Galaxy Boss', 'A free daily gift with a 7-stamp card', 'Lucky surprises and town decorations to earn', 'Investor Board perks that last forever', 'A town that grows as you play', 'Bright cartoon art, music and sound effects', 'Progress saved on your device']),
dict(slug='hop-heights', name='Hop Heights', genre='Platformer', color='#4aa8ff',
  tagline='A bright 3D obby parkour adventure: 60 stages across 6 themed worlds.',
  about=['Hop Heights is a bright 3D obby parkour game for phones and desktop browsers. Jump and climb through 60 short obstacle stages across 6 themed worlds: Candy Meadow, Lava Labs, Cloud Conveyor, Frosty Peaks, Neon Night and Star Summit.', 'Every stage ends on a checkpoint, so you never lose much progress. Collect stars to unlock new skins and trails.'],
  how=['Run with the joystick and tap the jump button to hop between platforms.', 'Avoid lava and other red hazards: touching them sends you back to the last checkpoint.', 'Ride moving platforms and conveyors, bounce on jump pads and keep your footing on ice.', 'Collect stars and spend them on skins and trails.'],
  controls=[('Move', 'Joystick', 'WASD / arrow keys'), ('Jump', 'Jump button', 'Space'), ('Camera', 'Drag on the right side', 'Mouse drag'), ('Pause', 'Pause button', 'Esc')],
  features=['60 stages across 6 themed worlds', 'Lava, conveyors, jump pads, ice and moving platforms', 'Checkpoints on every stage', 'Unlockable skins and trails', 'Bright 3D graphics with quality settings', 'Progress saved on your device']),
]
# ---------------------------------------------------------------- layout
CSS = """@font-face{font-family:"Zaib Display";src:url(/fonts/lilita-subset.woff) format("woff");font-display:swap}
:root{--bg:#0b0820;--line:rgba(255,255,255,.12);--txt:#f4f1ff;--mut:#b7b0d8;--a1:#a855f7;--a2:#22d3ee;--a3:#f472b6;
--display:"Zaib Display","Arial Rounded MT Bold","Trebuchet MS",system-ui,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}html{-webkit-text-size-adjust:100%}
body{min-height:100vh;color:var(--txt);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
background:radial-gradient(120% 60% at 50% -10%,#24124d 0%,#0b0820 55%,#06040f 100%) fixed,var(--bg)}
a{color:#c4b5fd}a:hover{color:#67e8f9}
.wrap{max-width:860px;margin:0 auto;padding:max(18px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) 28px max(16px,env(safe-area-inset-left))}
.top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:6px 0 18px}
.logo{font-family:var(--display);font-size:26px;text-decoration:none;color:#fff;text-shadow:0 2px 0 #4c1d95,0 0 18px rgba(168,85,247,.6)}
.top nav{display:flex;flex-wrap:wrap;gap:6px}
.top nav a{text-decoration:none;color:#d9ccff;font-size:14px;font-weight:600;padding:6px 12px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.05)}
.top nav a:hover{border-color:rgba(168,85,247,.6);color:#fff}
.panel{border-radius:22px;padding:clamp(18px,4vw,34px);background:linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,.03));
border:1px solid var(--line);box-shadow:0 10px 30px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.12)}
h1{font-family:var(--display);font-weight:400;font-size:clamp(36px,8vw,58px);line-height:1;margin-bottom:12px;
background:linear-gradient(100deg,#fff,#e9d5ff 40%,#67e8f9 60%,#f9a8d4);-webkit-background-clip:text;background-clip:text;color:transparent}
h2{font-family:var(--display);font-weight:400;font-size:26px;letter-spacing:.01em;margin:26px 0 8px;color:#f5f0ff}
h3{font-size:17px;margin:18px 0 6px}
p,li{color:#ddd8f5}p{margin:8px 0}ul,ol{margin:8px 0 8px 22px}li{margin:4px 0}
.lead{font-size:18px;color:var(--mut)}.small{font-size:14px;color:var(--mut)}
.hero{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:16px;border:1px solid var(--line);margin:14px 0 6px;background:#140f2e}
.genre{display:inline-block;padding:4px 10px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#fff;background:var(--gc,#a855f7);background:color-mix(in srgb,var(--gc,#a855f7) 55%,#000)}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:15px}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}th{color:#e9d5ff;font-weight:700}
.tbl{overflow-x:auto}
.play{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:54px;padding:0 28px;margin:14px 0 4px;border-radius:16px;text-decoration:none;
font-family:var(--display);font-size:24px;letter-spacing:.06em;color:#fff;background:linear-gradient(180deg,#c084fc 0%,#9333ea 55%,#7e22ce 100%);
box-shadow:0 6px 0 #4c1d95,0 10px 24px rgba(147,51,234,.45),inset 0 2px 0 rgba(255,255,255,.35);text-shadow:0 2px 0 rgba(59,7,100,.6)}
.play:hover{color:#fff;filter:brightness(1.1)}.play svg{width:22px;height:22px;fill:currentColor}
.cards{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(min(100%,240px),1fr));margin-top:10px}
.cards a{display:block;text-decoration:none;color:var(--txt);padding:14px;border-radius:16px;border:1px solid var(--line);background:rgba(255,255,255,.04)}
.cards a:hover{border-color:rgba(168,85,247,.6)}.cards b{font-family:var(--display);font-weight:400;font-size:21px;display:block}
footer{text-align:center;color:rgba(183,176,216,.75);font-size:13px;margin-top:26px}
footer nav{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 14px;margin-bottom:8px}footer a{color:#c4b5fd;text-decoration:none}
footer a:hover{text-decoration:underline}footer b{color:#e9d5ff}
.top nav a[aria-current="page"]{background:linear-gradient(180deg,#c084fc,#9333ea);border-color:transparent;color:#fff}
.crumbs{font-size:13px;color:var(--mut);margin-bottom:10px}.crumbs a{color:#c4b5fd;text-decoration:none}.crumbs a:hover{text-decoration:underline}
.h1post{font-size:clamp(30px,6.5vw,46px);line-height:1.08}
.playrow{margin:6px 0 10px}
.shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:14px 0}
.shots figure{margin:0}.shots img{display:block;width:100%;height:auto;border-radius:14px;border:1px solid var(--line);background:#140f2e}
.shots figcaption{font-size:13px;color:var(--mut);margin-top:6px;line-height:1.4}
.gcards{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(min(100%,240px),1fr));margin:12px 0}
.gcard{border-radius:16px;border:1px solid var(--line);background:rgba(255,255,255,.04);overflow:hidden;display:flex;flex-direction:column}
.gcard img{display:block;width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;background:#140f2e}
.gcard>div{padding:12px 14px 14px;display:flex;flex-direction:column;gap:6px;flex:1}
.gcard b{font-family:var(--display);font-weight:400;font-size:21px;color:#fff}
.btns{display:flex;gap:8px;margin-top:auto;padding-top:6px}
.mini,.ghost{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:88px;padding:0 16px;border-radius:12px;text-decoration:none;font-weight:800;font-size:15px}
.mini{color:#fff;background:linear-gradient(180deg,#c084fc,#9333ea);box-shadow:0 3px 0 #4c1d95}
.ghost{color:#e9d5ff;border:1px solid rgba(168,85,247,.55);background:rgba(168,85,247,.12)}
.mini:hover,.ghost:hover{color:#fff;filter:brightness(1.1)}
.posts{display:grid;gap:16px;margin-top:14px}
.post{display:grid;grid-template-columns:minmax(0,200px) 1fr;gap:14px;align-items:start;padding:12px;border-radius:16px;border:1px solid var(--line);background:rgba(255,255,255,.04)}
.post img{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:12px;display:block}
.post h2{font-size:22px;margin:4px 0}.post h2 a{color:#fff;text-decoration:none}.post p{margin:4px 0}
.more{font-weight:700;text-decoration:none;display:inline-block;padding:10px 0}
@media (max-width:520px){.post{grid-template-columns:1fr}}
footer p{margin:4px 0;color:rgba(183,176,216,.85)}
footer nav a{display:inline-block;padding:8px 2px}"""

PLAY_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15a1 1 0 0 0 1.53.85l12-7.5a1 1 0 0 0 0-1.7l-12-7.5A1 1 0 0 0 7 4.5z"/></svg>'
NAV_LINKS = [("/", "Games"), ("/games/", "Categories"), ("/guides/", "Guides"), ("/news/", "Tips & News"), ("/about/", "About")]
FOOTER_LINKS = NAV_LINKS + [("/contact/", "Contact"), ("/privacy/", "Privacy Policy"), ("/terms/", "Terms of Use")]

def live_links(links):
    """Hide Tips & News until at least one post is published (never link to an empty page)."""
    return [(u, t) for u, t in links if u != "/news/" or SITEGEN.posts]

def nav(active=None):
    return "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == active else ""}>{e(t)}</a>' for u, t in live_links(NAV_LINKS))

def footer():
    links = "".join(f'<a href="{u}">{e(t)}</a>' for u, t in live_links(FOOTER_LINKS))
    return (f'<footer><nav aria-label="Site">{links}</nav>'
            f'<p>Free games made by <b>{OWNER}</b> for players of all ages. No downloads, no sign-up, free to play.</p>'
            f'<p>© {datetime.date.today().year} Games by Zaib</p></footer>')

def page(path, title, desc, body, og_image="/img/og.jpg", ld=None, og_type="website", active=None, extra_head=""):
    url = SITE + path
    doc = f"""<!doctype html>
<html lang="en">
<head>
{GA_TAG}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="{OWNER}">
{ADSENSE_META}
{adsense_script(path)}
<meta name="theme-color" content="#0b0820">
<meta name="color-scheme" content="dark">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Games by Zaib">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<script src="/pwa.js" defer></script>
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Games by Zaib">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}{og_image}">
<style>{CSS}</style>
{"".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>" for x in (ld or []))}{extra_head}
</head>
<body>
<div class="wrap">
<header class="top"><a class="logo" href="/">Games by Zaib</a><nav aria-label="Main">{nav(active or path)}</nav></header>
<main class="panel">
{body}
</main>
{footer()}
</div>
</body>
</html>
"""
    out = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(doc)

def lis(items): return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"

# ---------------------------------------------------------------- game pages
def redirect_stub(old, new, title):
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>
<link rel="canonical" href="{SITE}{new}"><meta http-equiv="refresh" content="0; url={new}">
<meta name="viewport" content="width=device-width, initial-scale=1">
{ADSENSE_META}
</head><body style="background:#0b0820;color:#f4f1ff;font:16px system-ui,sans-serif;padding:24px">
<p>This page has moved to <a style="color:#c4b5fd" href="{new}">{e(title)}</a>.</p></body></html>
"""
    out = os.path.join(ROOT, old.strip("/"), "index.html"); os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "w").write(doc)

def game_page(g):
    if g['slug'] in SITEGEN.guides:  # the full guide replaces the old short page
        return redirect_stub(f"/games/{g['slug']}/", f"/guides/{g['slug']}/", SITEGEN.guides[g['slug']]['title'])
    # text fields may be given as a single string or a list of paragraphs/items (a bare string must not be iterated per letter)
    for k in ('about', 'how', 'features'):
        if isinstance(g.get(k), str): g[k] = [g[k]]
    rows = "".join(f"<tr><td>{e(a)}</td><td>{e(t)}</td><td>{e(k)}</td></tr>" for a, t, k in g["controls"])
    body = f"""<span class="genre" style="--gc:{g['color']}">{e(g['genre'])}</span>
<h1>{e(g['name'])}</h1>
<p class="lead">{e(g['tagline'])} Free to play in your browser, no download or sign-up.</p>
<a href="/{g['slug']}/"><img class="hero" src="/img/{g['slug']}.webp{IMG_V.get(g['slug'],'')}" alt="{e(g['name'])} gameplay screenshot" width="600" height="375"></a>
<a class="play" href="/{g['slug']}/">{PLAY_ICON}PLAY {e(g['name'].upper())}</a>
<h2>About the game</h2>
{''.join(f'<p>{e(p)}</p>' for p in g['about'])}
<h2>How to play</h2>
<ol>{''.join(f'<li>{e(s)}</li>' for s in g['how'])}</ol>
<h2>Controls</h2>
<div class="tbl"><table><thead><tr><th>Action</th><th>Touch</th><th>Keyboard / mouse</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Features</h2>
{lis(g['features'])}
<h2>Good to know</h2>
<p>{e(g['name'])} plays on phones, tablets and computers with nothing to install, and your progress is saved on this device. See our <a href="/privacy/">Privacy Policy</a>.</p>
<p>{e(g['name'])} was designed and made by {OWNER}. <a href="/">Browse all games</a> or read the <a href="/guides/">guides</a>.</p>
<a class="play" href="/{g['slug']}/">{PLAY_ICON}PLAY NOW</a>"""
    page(f"/games/{g['slug']}/", f"{g['name']}: How to Play, Controls & Features | Games by Zaib",
         f"{g['name']} by Zaib: {g['tagline']} How to play, controls and features. Free in your browser, no download.", body,
         og_image=f"/img/{g['slug']}.webp{IMG_V.get(g['slug'],'')}")

def games_index():
    pass  # /games/ is now the category index (tools/categories.py)

# ---------------------------------------------------------------- static pages
def contact_line():
    if EMAIL:
        return f'use the <a href="/contact/">Contact us</a> button on our contact page, or email <a href="mailto:{EMAIL}">{EMAIL}</a>'
    return 'visit the <a href="/contact/">contact page</a>'

def about():
    n = len([g for g in GAME_INFO])
    cats = {}
    for g in GAME_INFO: cats.setdefault(g["genre"], []).append(g)
    body = f"""<h1>About Games by Zaib</h1>
<p class="lead">Games by Zaib is a home for free, colourful games that you can play straight away on a phone, tablet or computer. There is nothing to install, no account to make and nothing to buy.</p>
<h2 id="who-makes-these-games">Who makes these games</h2>
<p>Games by Zaib is made by Jahan Zaib, an independent game maker based in Malaysia. Zaib builds free games that play on any device, from a small phone to a wide computer screen, with no download and no sign-up. Every game, guide and post on this site comes from Zaib, and you can reach Zaib any time from the <a href="/contact/">contact page</a>.</p>
<h2>What you will find here</h2>
<p>The site has {n} games right now, and they cover a lot of ground. Some are quick: a one-tap runner, a fruit-merging puzzle or a five-minute football match. Others are longer projects that you return to over days, like building a town from a single lemonade stand, raising a baby cat, running a farm or exploring a 3D city with a 22-mission story. Every game saves your progress on your device, so you can close it and carry on later.</p>
<p>Alongside the games there are <a href="/guides/">guides</a> for each one{' and a <a href="/news/">Tips &amp; News</a> section with beginner walkthroughs, round-ups and notes on what has changed' if SITEGEN.posts else ''}. The guides explain the controls, the worlds and levels, and the tricks that help when you get stuck.</p>
<h2>Who the games are for</h2>
<p>Most of the games are made for everyone: kids, parents, grandparents and anyone who wants a short break. A few, such as Silly Sprout Garden, Beat Buddies, Betta Bestie and Number Dash, are built especially for younger players, with big buttons and little or no reading needed. The action games keep things cartoon-style: robots pop into bolts and stars, pirates wave a white flag and sail away, and the zombies in Horde Breaker and 30 Floors Up are goofy rather than scary.</p>
<h2 id="made-by-zaib">Made by Zaib</h2>
<p>Every game on this site is designed, built and hand-tested by Zaib. That includes the ideas, the levels, the characters, the art, the music and the writing. Zaib plays each game on phone, tablet and computer screens, in portrait and landscape, from small phones up to wide monitors, and keeps playing it after launch to fix problems and add improvements. The guides and posts on this site are written by Zaib too, from playing the games.</p>
<p>Characters such as Kedim the ginger cat (star of Kedim Therapist, Kedim's Snack Swing and Kedimz Adventure) and Baby Kedim the black kitten are original. Teams, clubs, rivals and towns in the games are made up.</p>
<h2>How a game is made and tested</h2>
<p>Each game starts with a simple idea that should be fun within the first minute, such as "tap a car to drive it out of a packed car park" or "drag a hungry black hole around a city". From there it grows in small steps: first the core action, then levels or upgrades, then sound, music and polish.</p>
<p>Before a game goes live, and again after every update, it is checked for things like:</p>
<ul><li>buttons that are big enough for small fingers and never hidden behind other things on screen</li>
<li>text that fits on small phones, large tablets and wide computer screens, in both portrait and landscape</li>
<li>progress that saves properly and survives closing and reopening the game</li>
<li>a fair difficulty curve, with every level possible to finish</li>
<li>no crashes or frozen screens during long play sessions</li></ul>
<p>Games are updated often. Recent examples include Boss Town Tycoon getting daily gifts, town missions and clearer number displays, Rail Rush growing to 40 levels with a Bonus Lines world, and many games getting a Share button placed so it never covers the action. {'You can read about changes like these in <a href="/news/">Tips &amp; News</a>.' if SITEGEN.posts else ''}</p>
<h2>Safe for kids</h2>
<ul><li>No chat, no friend lists and no way to talk to strangers.</li>
<li>No accounts, so children never type in a name, email or password.</li>
<li>No real-money purchases. Coins and upgrades are earned only by playing.</li>
<li>No gore and no bad language. Conflict is cartoon-style and silly.</li>
<li><strong>Ads kept out of the way.</strong> If ads appear on this site, they follow our <a href="/privacy/">Privacy Policy</a> and stay clear of your game screen.</li></ul>
<p>Grown-ups can read the <a href="/privacy/">Privacy Policy</a> to see exactly what is and is not collected.</p>
<h2>Free to play</h2>
<p>All the games are free. To help pay for making new games and keeping the site running, the site may show ads from Google on its pages, as explained in the <a href="/privacy/">Privacy Policy</a>.</p>
<h2>Getting help</h2>
<p>Stuck on a level or wondering how saving works? Every game has a full <a href="/guides/">guide</a>, and you can reach Zaib with the Contact us button on the <a href="/contact/">contact page</a>.</p>"""
    ld = [{"@context": "https://schema.org", "@type": "AboutPage", "name": "About Games by Zaib", "url": SITE + "/about/",
           "mainEntity": {"@type": "Organization", "name": "Games by Zaib", "url": SITE + "/", "logo": SITE + "/img/icon-512.png",
                          "address": {"@type": "PostalAddress", "addressCountry": "MY"},
                          "founder": {"@type": "Person", "name": "Jahan Zaib", "alternateName": OWNER, "jobTitle": "Independent game maker"}}}]
    page("/about/", "About Games by Zaib: Free Family-Friendly Games Made by Zaib",
         "Who makes Games by Zaib, how each game is designed and tested, why the games are safe for kids, and how the site stays free to play.", body, ld=ld)

def contact():
    if EMAIL:
        how = f"""<h2>Contact us</h2>
<p><a class="play" href="mailto:{EMAIL}?subject=Games%20by%20Zaib">✉ Contact us</a></p>
<p>The button opens a new email in your email app. You can also write to <a href="mailto:{EMAIL}">{EMAIL}</a> directly. Replies can take a few days.</p>
<h2>Before you write: quick answers</h2>
<p>Most questions are about controls, saving or a tricky level. Each game has a full <a href="/guides/">guide</a> written from our own play, with a controls table, beginner tips and an FAQ.</p>
<p>Every game saves your progress on the device and browser you play on. There are no accounts, so progress does not move between devices, and clearing your browser data for zaibgames.com resets it. If a game seems stuck, reloading the page is safe: your progress is kept.</p>"""
    else:
        how = None
    if how:
        body = f"""<h1>Contact</h1>
<p class="lead">Feedback, bug reports, level ideas and questions from parents are all welcome. Every message is read by Zaib, who makes the games.</p>
{how}
<h2>Reporting a bug</h2>
<p>To help fix a problem quickly, please include:</p>
<ul><li>the name of the game and what you were doing when it happened (for example "Juicy Merge, Daily Challenge, after a Shake")</li>
<li>your device and whether you were holding it upright or sideways</li>
<li>a screenshot, if you can</li></ul>
<h2>Parents and privacy</h2>
<p>The games do not ask for names, emails or accounts. For any question about privacy or the information described in our <a href="/privacy/">Privacy Policy</a>, use the Contact us button and mark your message "Privacy".</p>
"""
    else:
        body = """<h1>Contact</h1>
<p class="lead">Games by Zaib is a small independent studio. We do not run a contact form or publish a contact email at the moment, and we never publish anyone's personal contact details. This page explains where to find answers in the meantime.</p>
<h2>Questions about a game</h2>
<p>Almost every question we see is about controls, saving or a tricky level. Each game has a full <a href="/guides/">guide</a> written from our own play, with a controls table, beginner tips, a walkthrough of the first levels and an FAQ. The <a href="/news/">Tips &amp; News</a> section adds round-ups, comparisons and beginner lessons across several games.</p>
<h2>Saves and progress</h2>
<p>Every game saves your progress on the device and browser you play on. There are no accounts, so progress does not move between devices, and clearing your browser data for zaibgames.com resets it. If a game seems stuck, reloading the page is safe: your progress is kept.</p>
<h2>How problems get fixed</h2>
<p>Every game is play-tested on phones held upright and sideways, on tablets and on computers, both before release and in regular checks afterwards. Bugs found that way are fixed and released as updates, and the guides list notable changes under "What changed after testing".</p>
<h2>Parents and privacy</h2>
<p>The games do not ask for names, emails or accounts, and there is nothing to buy with real money. Our <a href="/privacy/">Privacy Policy</a> explains what information the site uses, and our <a href="/about/">About page</a> explains who makes the games and how they are tested.</p>
"""
    page("/contact/", "Contact and Help: Games by Zaib",
         ("Contact Games by Zaib: send feedback, bug reports, level ideas or privacy questions by email, and find quick answers about controls, saves and tricky levels." if EMAIL else "How to get help with Games by Zaib: where to find answers about controls, saves and tricky levels, how games are tested and fixed, and privacy information for parents."), body)

def privacy():
    body = f"""<h1>Privacy Policy</h1>
<p class="small">Last updated: {UPDATED}</p>
<p>This Privacy Policy explains how Games by Zaib (<a href="{SITE}/">zaibgames.com</a>, "the site", "we", "us") handles information when you visit the site and play its games. By using the site you agree to this policy.</p>

<h2>Summary</h2>
<ul><li>You can play every game without an account. We do not ask for your name, email address or any other account details.</li>
<li>Game progress and settings are saved only on your device.</li>
<li>We use Google Analytics to count visits to the site (see <a href="#analytics">Analytics</a>).</li>
<li>Third-party vendors, including Google, may use cookies to show ads based on your visits to this and other websites. You can opt out of personalised advertising (see <a href="#ads">Advertising and cookies</a>).</li>
<li>Visitors in the EEA, the UK and Switzerland are asked for consent before personalised ads are used (see <a href="#consent">Consent</a>).</li></ul>

<h2>Information we collect</h2>
<h3>No account data</h3>
<p>The site has no registration, login, user profiles, chat or comment features. We do not collect your name, email address, phone number, payment details or other account data while you browse or play.</p>
<h3>Game saves on your device</h3>
<p>Our games use your browser's storage on your device to remember things like unlocked levels, coins, high scores, items bought with in-game coins and settings such as sound and controls. This data stays on your device. It is not sent to us and we cannot see it. You can delete it at any time with a game's reset option or by clearing your browser's site data for zaibgames.com.</p>
<h3>Information you send us</h3>
<p>If you contact us, we receive your contact details and whatever you write. We use it only to reply to you and do not share it or add you to any mailing list.</p>
<h3>Hosting</h3>
<p>The site is served by a third-party hosting provider. Like any web host, it may process technical information such as your IP address and browser type to deliver the pages and keep the service secure.</p>
<h3 id="analytics">Analytics</h3>
<p>The site uses Google Analytics to measure visits, such as how many people visit, which pages and games they open and roughly where they come from. Google Analytics uses cookies and similar technologies, and the information it collects is processed by Google. See <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">How Google uses information from sites or apps that use our services</a>. You can opt out of Google Analytics with the <a href="https://tools.google.com/dlpage/gaoptout" rel="noopener">Google Analytics Opt-out Browser Add-on</a>.</p>

<h2 id="ads">Advertising and cookies</h2>
<p>To keep the games free, we use or may use Google and other third-party advertising vendors to show ads on the site's pages. Ads are never shown inside or over a game while you play.</p>
<ul>
<li>Third-party vendors, including Google, use cookies to serve ads based on a user's prior visits to this website or other websites.</li>
<li>Google's use of advertising cookies enables it and its partners to serve ads to our users based on their visits to this site and/or other sites on the Internet.</li>
<li>You may opt out of personalised advertising by visiting <a href="https://adssettings.google.com" rel="noopener">Google Ads Settings</a> (adssettings.google.com).</li>
<li>You can also opt out of some third-party vendors' use of cookies for personalised advertising by visiting <a href="https://www.aboutads.info" rel="noopener">www.aboutads.info</a> (and <a href="https://www.youronlinechoices.eu" rel="noopener">www.youronlinechoices.eu</a> in Europe).</li>
</ul>
<p>Cookies are small text files stored by your browser. Ad vendors may also use similar technologies such as web beacons, device identifiers and local storage to measure ads and prevent fraud. To learn more, see <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">How Google uses information from sites or apps that use our services</a> and <a href="https://policies.google.com/technologies/ads" rel="noopener">How Google uses cookies in advertising</a>.</p>
<p>If you opt out, you may still see ads, but they will be less relevant to you. You can also block or delete cookies in your browser settings. The games will still work, although blocking site storage stops your progress from being saved.</p>

<h2 id="consent">Consent for visitors in the EEA, UK and Switzerland</h2>
<p>Where required by law (for example under the GDPR and UK GDPR), when ads are shown we ask for your consent through a consent message from a Google-certified consent management platform before personalised ads or non-essential cookies are used. The message lets you accept, decline or choose your options, and you can change or withdraw your choice at any time through the same message. Where personalised ads are not allowed, only non-personalised or limited ads are shown.</p>

<h2>Children's privacy</h2>
<p>Our games are family-friendly and many are made with children in mind. We do not knowingly collect personal information from children: there are no accounts, no chat and nothing to type in. Where our pages may be visited by children, we ask our advertising partners to treat those visits appropriately, which can mean showing only non-personalised ads. Children should ask a parent or guardian before contacting anyone online, including us. If you are a parent or guardian and believe your child has sent us personal information, contact us and we will delete it.</p>

<h2>Your rights</h2>
<p>Depending on where you live, you may have rights to access, correct or delete personal data we hold about you. Since we only hold information you send us, please {contact_line()} to make a request.</p>

<h2>Third-party links</h2>
<p>The site may link to other websites. We are not responsible for their content or privacy practices, so please review their privacy policies.</p>

<h2>Changes to this policy</h2>
<p>We may update this policy, for example when ads start appearing or new features are added. The "Last updated" date at the top shows when it last changed.</p>

<h2>Contact</h2>
<p>Questions about this policy? Please {contact_line()}.<br>Games by Zaib</p>"""
    page("/privacy/", "Privacy Policy | Games by Zaib",
         "How Games by Zaib handles your information: game saves stay on your device, Google Analytics, advertising cookies from Google, consent choices and children's privacy.", body)

def terms():
    body = f"""<h1>Terms of Use</h1>
<p class="small">Last updated: {UPDATED}</p>
<p>These terms apply to your use of Games by Zaib at zaibgames.com ("the site"). By using the site you agree to them. If you do not agree, please do not use the site.</p>
<h2>Using the games</h2>
<p>The games are free to play for personal, non-commercial fun. You agree not to:</p>
<ul><li>copy, change, share, sell or re-host the games or their art, music or text without written permission</li>
<li>embed the games on other websites in a way that presents them as your own or removes credits</li>
<li>try to disrupt, overload or attack the site, or interfere with any advertising shown on it, including by creating fake ad clicks or views</li>
<li>use the site in any way that breaks the law</li></ul>
<h2>Ownership</h2>
<p>The games, including their characters, artwork, music, sound effects and text, are the work of Games by Zaib and are protected by copyright. All rights are reserved except where stated. Any teams, clubs, players, towns or rivals in the games are made up. Some fonts are used under their open licences.</p>
<h2>In-game items</h2>
<p>Coins, upgrades and other in-game items are earned through play only. They have no real-world value, cannot be bought, sold or exchanged, and may be lost if your browser data is cleared.</p>
<h2>Advertising</h2>
<p>The site may show ads from third parties such as Google on its pages, but not inside games while you play. We are not responsible for the content of ads or for other websites they link to. See our <a href="/privacy/">Privacy Policy</a> for how advertising cookies are used.</p>
<h2>No warranty</h2>
<p>The site and games are provided "as is" and "as available", without warranties of any kind. We do not promise that they will always be available, error-free or work on every device, or that saved progress will be kept.</p>
<h2>Limitation of liability</h2>
<p>To the fullest extent allowed by law, Games by Zaib is not liable for any indirect, incidental or consequential loss or damage arising from your use of, or inability to use, the site or games.</p>
<h2>Health note</h2>
<p>Take regular breaks while playing. Some games contain flashing effects and screen shake; many games let you reduce effects in their settings.</p>
<h2>Changes</h2>
<p>We may update these terms or change, add or remove games at any time. Using the site after a change means you accept the updated terms.</p>
<h2>Governing law</h2>
<p>These terms are governed by the laws of Malaysia.</p>
<h2>Contact</h2>
<p>Please {contact_line()}.</p>"""
    page("/terms/", "Terms of Use | Games by Zaib", "The rules for using Games by Zaib: free personal play, ownership of the games, in-game coins, advertising and health notes.", body)

# ---------------------------------------------------------------- 404 page
def notfound():
    """Friendly 'page not found' screen with the full site nav and footer (served for any missing address)."""
    popular = [g for g in GAME_INFO][:6]
    games = "".join(f'<li><a href="/{g["slug"]}/">{e(g["name"])}</a> · <a href="{SITEGEN.guide_url(g["slug"])}">guide</a></li>' for g in popular)
    body = f"""<h1>Oops, this page wandered off</h1>
<p class="lead">We looked everywhere, even under the sofa with Kedim the cat, but there is nothing at this address. It may have moved, or the link may have a small typo.</p>
<p><a class="play" href="/">Back to all games</a></p>
<h2>Where would you like to go?</h2>
<ul>
<li><a href="/">Home</a>: all {len(GAME_INFO)} free games, ready to play straight away</li>
<li><a href="/guides/">Game guides</a>: controls, levels and tips for every game</li>
<li><a href="/news/">Tips &amp; News</a>: round-ups, beginner tips and what is new</li>
<li><a href="/games/">Game categories</a>: puzzle, idle, racing, action, kids and sports</li>
</ul>
<h2>Popular right now</h2>
<ul>{games}</ul>
<p>Still stuck? Visit our <a href="/contact/">Contact</a> page and tell us which link brought you here, so we can fix it.</p>"""
    page("/404/", "Page not found | Games by Zaib", "This page could not be found. Find all free games, guides and tips on Games by Zaib.", body)
    src = os.path.join(ROOT, "404", "index.html")
    h = open(src).read()
    h = re.sub(r'<link rel="canonical"[^>]*>\n?', "", h)
    h = re.sub(r'<meta property="og:url"[^>]*>\n?', "", h)
    open(os.path.join(ROOT, "404.html"), "w").write(h)
    os.remove(src); os.rmdir(os.path.dirname(src))

# ---------------------------------------------------------------- sitemap/robots
def game_paths():
    """Game paths from the GAMES array in index.template.html (plus GAME_INFO)."""
    src = open(os.path.join(ROOT, "index.template.html")).read()
    m = re.search(r"const GAMES = \[(.*?)\n\];", src, re.S)
    paths = []
    for u in re.findall(r'url:\s*"([^"]+)"', m.group(1) if m else ""):
        u = re.sub(r"^https?://(wahidzeb\.github\.io|zaibgames\.com)", "", u)
        if u.startswith("/"):
            paths.append(u if u.endswith("/") else u + "/")
    for g in GAME_INFO:
        if f"/{g['slug']}/" not in paths: paths.append(f"/{g['slug']}/")
    return paths

def live_lastmod(slug):
    """Last update date of a game: newest 'SHIPPED/shipped' date for it in the coordination logs, else LASTMOD."""
    return GAME_LASTMOD.get(slug, LASTMOD)

def sitemap():
    UNCHANGED = "2026-10-27"  # pages whose text did not change in the 2026-11-05 update keep their last real change date
    pages = [("/", TODAY, "1.0"), ("/about/", TODAY, "0.5"), ("/contact/", UNCHANGED, "0.4"), ("/privacy/", UNCHANGED, "0.3"), ("/terms/", UNCHANGED, "0.3")]
    pages += [(u, (UNCHANGED if u == "/guides/" else d), pr) for u, d, pr in SITEGEN.urls()]
    pages += [(u, UNCHANGED, "0.7") for u in CAT_URLS]
    # play pages: they now carry the About text in their own HTML, so list them with the build date
    import glob as _g
    _slugs = sorted(os.path.splitext(os.path.basename(f))[0] for f in _g.glob(os.path.join(ROOT, "content", "guides", "*.md")))
    pages += [("/" + s + "/", TODAY, "0.6") for s in _slugs]
    pages += [(f"/games/{g['slug']}/", LASTMOD, "0.5") for g in GAME_INFO if g['slug'] not in SITEGEN.guides]
    # Game play screens (/<slug>/) stay crawlable and linked, but are left out of the sitemap so it lists the content pages.
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"  <url><loc>{SITE}{p}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>" for p, d, pr in pages]
    xml.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(xml) + "\n")
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /content/\nDisallow: /tools/\nDisallow: /index.template.html\nDisallow: /README.md\n\nSitemap: {SITE}/sitemap.xml\n")

def sort_by_hub_order():
    """Keep the guides list / about page in the same ranked order as the hub's GAMES array."""
    order = [p.strip("/") for p in game_paths()]
    GAME_INFO.sort(key=lambda g: order.index(g["slug"]) if g["slug"] in order else len(order))

def hub_home():
    """Fill the static nav, footer and crawlable game list into the built index.html."""
    f = os.path.join(ROOT, "index.html")
    if not os.path.exists(f): return
    h = open(f).read()
    h = re.sub(r"<!--NAV-->.*?<!--/NAV-->", lambda m: "<!--NAV-->" + nav("/") + "<!--/NAV-->", h, flags=re.S)
    h = re.sub(r"<!--FOOTER-->.*?<!--/FOOTER-->", lambda m: "<!--FOOTER-->" + footer() + "<!--/FOOTER-->", h, flags=re.S)
    h = re.sub(r"<!--CATS-->.*?<!--/CATS-->", lambda m: "<!--CATS-->" + categories_html() + "<!--/CATS-->", h, flags=re.S)
    h = h.replace("/*GUIDES*/[]/*/GUIDES*/", json.dumps(sorted(SITEGEN.guides)))
    for slug in SITEGEN.guides: h = h.replace(f'href="/games/{slug}/"', f'href="/guides/{slug}/"')
    open(f, "w").write(h)

CAT_BLURBS = [
 ("Kids", "Games for younger players", "Big buttons, bright colours and very little reading. Dress a sister and brother for Hari Raya, learn Arabic letters, short surahs and how to make wudu on Noor Island, grow silly creature-plants, care for a pet fish, mix songs with singing buddies, or sneak past cheeky raccoons to rescue cute critters. Nothing here is scary, and nobody ever gets hurt."),
 ("Casual", "Cozy, idle and relaxing games", "Games you can enjoy at your own pace, plus a busy burger diner when you want a rush. Build a business empire that keeps earning while you are away, decorate rooms for picky clients, run a farm, chat with silly patients in a cat's therapy office or raise a baby kitten. Your progress is saved on your device, so short sessions are fine."),
 ("Puzzle", "Puzzle and brain games", "Think first, then tap. Untangle car parks, slide clay blocks through matching gates, swing a fish treat into a hungry cat's mouth, switch train tracks and merge fruit all the way to a watermelon. Every level can be solved, and most have three stars to chase."),
 ("Action", "Action and adventure", "Quick reflexes and cartoon chaos: space cats, toy robots, a hungry shark, a black hole that swallows a city, a 3D obstacle course and a pirate sea to explore. Fights stay silly and gore-free, and many games aim and fire for you so you can focus on moving."),
 ("Racing", "Driving, flying and open worlds", "Get behind the wheel or the controls. Race cartoon street cars through sunny city traffic, ride in a motorbike race, fly seven planes through island missions, haul tricky cargo in a big truck or explore a friendly 3D city where drivers happily lend you their car."),
 ("Sports", "Sports games", "Short, fast matches with simple swipe controls: arcade football with power shots and a full league, and 3D badminton with jump smashes. Both let two players share one phone."),
]

CAT_URLS = []
import categories
CAT_PAGE = {'Kids': 'kids', 'Puzzle': 'puzzle', 'Action': 'action', 'Racing': 'racing', 'Sports': 'sports'}

def categories_html():
    src = open(os.path.join(ROOT, "index.template.html")).read()
    m = re.search(r"const GAMES = \[(.*?)\n\];", src, re.S)
    rows = re.findall(r'name:\s*"([^"]+)".*?url:\s*"/([^"/]+)/".*?cat:\s*"([^"]+)"', m.group(1))
    out = ['<h2 id="cats-h">Find your kind of game</h2>']
    for cat, title, blurb in CAT_BLURBS:
        games = [(n, s_) for n, s_, c in rows if c == cat]
        if not games: continue
        items = "".join(f'<li><a href="/{s_}/">{e(n)}</a> <span>(<a href="{SITEGEN.guide_url(s_)}">guide</a>)</span></li>' for n, s_ in games)
        h3 = f'<a href="/games/{CAT_PAGE[cat]}/">{e(title)}</a>' if cat in CAT_PAGE else e(title)
        out.append(f'<div class="cat"><h3>{h3}</h3><p>{e(blurb)}</p><ul>{items}</ul></div>')
    out.append('<p class="catall">Browse by category: ' + " · ".join(f'<a href="/games/{c[0]}/">{e(c[2])}</a>' for c in categories.CATEGORIES) + ' · <a href="/games/">all categories</a></p>')
    return "".join(out)

GAME_LASTMOD = {}
try:
    GAME_LASTMOD = json.load(open(os.path.join(ROOT, "tools", "game-lastmod.json")))
except Exception:
    pass

sort_by_hub_order()
SITEGEN = zgsite.Site(ROOT, page, SITE, OWNER, GAME_INFO, IMG_V, TODAY)

if __name__ == "__main__":
    for g in GAME_INFO: game_page(g)
    games_index(); about(); contact(); privacy(); terms()
    SITEGEN.build(); CAT_URLS[:] = categories.build(page, SITEGEN, SITE, {p["slug"] for p in SITEGEN.posts}); sitemap(); hub_home(); notfound()
    print("info pages, guides, news, sitemap.xml and robots.txt built")
