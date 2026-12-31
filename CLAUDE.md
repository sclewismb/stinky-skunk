# Stinky Skunk: Trash Eater

A silly kids' game for phones and tablets. The game is `index.html`: plain JavaScript drawing on a 2D canvas. The skunk himself is 3D, in `skunk3d.js`, using three.js r159 (`lib/three.min.js`, MIT; the last version that loads as a plain script). No framework, build step, model files or sound files. Around it: `fonts/` (Lilita One, free OFL licence), `icons/`, `manifest.webmanifest` and `sw.js` (Home Screen install and offline play).

The player is Brooks. His name is the `KID` constant at the top of the script and shows on screen and in speech. The site is public, so use his first name only: no surname, age, photo or other details. The app name is also in `manifest.webmanifest`, `<title>` and `apple-mobile-web-app-title`.

## The original idea (the player's own words)
> Stinky skunk trash eater dress up new levels items mobs house eat food take bath wash hands fought in the toilet. Take a shower because of the bath go to bed watch a video.

Every part of that is in the game. Keep it all when changing things.

## Run and test
- Play: open `index.html` in a browser. Use the browser's phone view for the right shape.
- Test (needs Python): `pip install playwright`, `playwright install chromium`, then `python tests/play.py`. It plays level 1 and the whole house, and saves a picture of every screen in `tests/shots/`. Run it after each change and look at the pictures.
- Test the installable copy: `python tests/offline.py` (offline, saved progress, updates). Run it after touching `sw.js`, the manifest, fonts or icons.
- Publishing: raise the number in `CACHE` in `sw.js` every time, or open games won't notice the new version. A new file the game needs offline must be added to `FILES` there.
- Opened as a local file, the page exposes `window.__g` for testing: `__g.go('toilet')` jumps to a scene, `__g.sv()` returns the live save (e.g. `__g.sv().coins = 999`). It is off when hosted.

## Rules for the game
- For young kids: few words, big buttons, simple reading. New instructions go through `tell()` (shows and speaks) or `say()` (speaks only). The Voice button (`voiceBtn()`, on the title and pet screens) sets `sv.quiet`, which stops the spoken words but not the other sounds.
- No losing and no game over. A bump costs one piece of trash.
- Gross and funny, never scary or mean.
- All characters are original. Don't add characters, logos or art from other games or shows.
- Touch first. Buttons at least 44 px. It must also work with the sound off.
- No ads, accounts, tracking, chat or real-money purchases.

## The pet screen (the heart of the game)
`title` -> `pet`: a big skunk to poke, stroke and talk to. Brooks asked for the game to feel like My Talking Tom. Borrow that style of play only, never its character, art, sounds or name.
- `S.pet.part(p)` says what was touched (head, belly, feet, tail), `tap` picks the reaction, `m.r` is the current one and `draw` turns it into a pose for `skunk()` (`look`, `happy`, `blush`, `talk`, `ear`, `sleepy`). Five quick taps on the head or tail give a surprise.
- Talk: `listen()` records until a pause, `repeat()` plays it back 1.5x faster. Sound stays in memory, is never saved or sent, and the microphone is on only while listening. Keep it that way.
- Copy me: the camera switch makes him copy whoever is in front of it (arms, lean, head, mouth, eyes, side steps, jumps). See below.
- Need circles: `sv.need` 0 to 1. `NEED` is how fast each drops, `FILL` what a room refills. They never empty and nothing bad happens. `visit('toilet','wash')` plays rooms, then returns to the pet without moving the level on.
- Test: `python tests/pet.py`.

## The camera copycat (`copycat.js`, `camera/`)
- Off until someone taps the switch on the pet screen, and off again on tapping it, leaving that screen or leaving the app. It is never remembered as on. The button flashes slowly the whole time it is on; keep that, as the family chose it instead of showing the camera picture.
- **Pictures must never be saved or sent.** `camera()` in `index.html` passes them to `copycat.js` (a worker on the same device), which returns a few numbers. The worker blocks every request except reading the game's own files. Keep that.
- `camera/` is Google's MediaPipe 0.10.21, unchanged. **Do not update to 1.x: it sends usage statistics to Google.** The files are about 19 MB, so they are fetched only when the camera is first used, then kept for offline play in their own cache (`CAMERA` in `sw.js`; change its number only if those files change).
- Two copies of the worker run at once, one for the body and one for the face (`camera()`, `faceHelp()`), so neither waits for the other. `camSend()` gives each a small picture: the whole view for the body, a close-up of the head for the face. If the face one can't start, arms and body still copy.
- Running the tracking on the graphics chip was tried: about 50% quicker, but it froze the game for nearly 3 seconds while starting. Don't switch to it without solving that.
- `camStep()` smooths the numbers into `cam`, and `o.cam` poses him in `skunk3d.js` and `blocks3d.js`. Everything is mirrored. The close-up of the head means it works from far enough back to see the arms.
- While it is on, the game draws 30 times a second and the fluffy look gets a lighter coat, or the tracking falls behind.
- Test: `python tests/camera.py`, with a pretend person from `tests/dummy.js`. Run it alone: it is sensitive to a busy computer.

## The 3D skunk (`skunk3d.js`)
- `skunk(x,y,s,o)` in `index.html` asks `S3.shot()` for a picture of him and draws it on the 2D canvas. `still:1` keeps the picture for reuse (closet tiles).
- Fur is many thin shells drawn by the `FURV`/`FURF` shaders; `PART` picks the markings. Poses are in `pose()`, clothes in `MAKE` (same ids as `ITEMS`).
- `pace()` lowers his detail if a device is slow. With no WebGL, or if far too slow, `skunkFlat()` draws the old flat skunk, so new clothes need a drawing in both places.
- His canvas size is set once at start (`S3.room`). Changing it mid-game causes a half-second pause.

## Everything else in 3D (`props3d.js`)
- Animals, trash, food, power-ups, furniture and the toilet monster are 3D models that are photographed once and reused. `spr(name, frame)` in `index.html` draws one at the current spot, inside `at()`. Mobs have frames 0 to 7 (moving) and 8 (dizzy).
- Every model has a flat drawing behind it for devices without 3D (`spr(...)||flat drawing`). Keep both.
- `warmUp()` takes the pictures one per frame on the title, pet and win screens so rooms open without a pause. Add new models to the list in `start()` or `warmLevel()`.
- Streets and rooms are painted once by `backdrop()` (`scenery()`, `room()`, `petRoom()`). Never paint those every frame.
- Tests need a graphics chip: without one the 3D is slow and timings fail.

## The block look (`blocks3d.js`)
Brooks asked for a Minecraft theme. The game opens in a block world; the button on the title screen switches between Blocks and Fluffy (`sv.look`, then the page reloads). Both looks must keep working. It is our own block art: never use Minecraft's name, logo, characters, textures, font or sounds.
- `BLK` in `index.html` is true in the block look. `Blocks3D()` replaces the models in `props3d.js` (same names) and gives `S3.alt` a block skunk.
- `vox()` turns any 3D model into cubes by itself, so new trash, food, furniture and hats need no extra work (`CELL` sets the cube size). Animals, karts, trees and the skunk are built by hand from boxes with `B()`. A new mob needs a block version there, or it gets the automatic one with no movement.
- The block skunk's face is a 32 x 26 picture painted by `faceTex()`. Face items and outfits are in `WEAR`; a new one needs a row in `WEAR` and `KIND`.
- `blockScene()` and `blockRoom()` paint streets and rooms; `chunky()` turns any backdrop into big pixels. `pixT()` draws the pixel letters from `PX` (text with a letter not in `PX` uses the normal font).
- In the block look, `roundRect`, `ellipse` and `arc` are changed to draw square shapes. Only full circles are affected.
- Brooks wants greens, browns and greys here, not pinks, purples or reds. `EARTH` swaps the fluffy look's colours for backgrounds and buttons; the `if(BLK)` lines after `LV` and `KT` do it for streets and tracks.
- The tests run in the block look, because it is the default.

## Brooks and Dadda
The switch on the title and pet screens (`whoSwitch()`) changes who is playing: `sv.wear.who` is `brooks` or `dadda`, and `KID` is the name used on screen and in speech. Each keeps his own clothes (`sv.other` holds the one not playing); coins, level and race places are shared.
- Both are still skunks, with a few features taken from family photos. Brooks: brown hair with dark pink streaks, blue-green eyes, a grin with a gap, Christmas tree pyjamas. Dadda: brown hair, black glasses, stubble, blue hoodie, blue kart with a D. The photos are not in the project: never add them, and put no brand logos on the clothes.
- `S3.wearing()` decides what shows: a hat hides the hair, shades hide the glasses, the jersey and trash can hide the pyjamas or hoodie. The parts are `hairB`, `hairD`, `specs`, `pjs` and `hoodie` in `MAKE` (`skunk3d.js`) and `WEAR` (`blocks3d.js`), with simple versions in `skunkFlat()`.
- Test: `python tests/who.py`; the Voice button has `python tests/voice.py`.

## Stinky Kart (racing)
Opened by the Race buttons on the title and pet screens: `karts` (pick a track) -> `race`. It is our own kart game: don't copy names, characters, tracks or items from other racing games.
- Tracks: one row in `KT` per row in `LV` (road colours, roadside things, how hard each of the 8 stretches bends, hill height). All are open from the start. 3 laps, about a minute.
- Karts drive themselves; hold a side (or arrow keys) to steer, tap the green button (or Space) to use the pick-up in `GEAR`. With no steering the kart stays on the road. Every place wins coins (`PRIZE`), so nobody loses.
- The rocket (`r.rk`, `rockets()`) chases the racer just in front, including the other player; a shield blocks it. It isn't given to whoever is in first place.
- `bends()` works out how the road curves. Its first slope must count only the part of that stretch still ahead, or corners jerk. `python tests/smooth.py` checks this, and that no part of the skunk flashes (two block faces at the same depth).
- `RIV`: each rival tries to stay a set distance ahead, shrinking to level by the end, so there is always someone to chase. Good driving wins.
- The race world is real 3D, drawn with WebGL in its own layer under the game's canvas (`roadGL()`, `quad4()`, `roadEnd()`), above the sky layers (`drawSky()`). `view()` builds it each frame: ground, kerbs, land (`KT[i].land`), a tunnel (`tun`, `tw`), ramps and the start arch. Every corner has a distance, so near things hide far ones. Patterns (rough ground, windows, water) are in the shader in `roadGL()` and repeat every 1920 units, so keep pattern sizes that divide into that.
- Trees, rivals and pick-ups are the photographed models standing in that world as flat cards (`card()`, through `thing()`). Your own kart, effects and anything nearer than it are drawn on the 2D canvas on top. Karts have 6 pictures, and `turn()` picks the one that fits the bend. Without WebGL the old flat drawing is used: keep both working.
- Ramps (`RAMPS`, `hop()`) go right across the road, with coins in the air. Drifting: hold one side for 0.55 s, then let go for a boost (bigger from 1.2 s). Super start: touch while the 1 is showing. Slipstream: a second close behind someone. Each coin adds a little speed, up to 10.
- The view leans into corners by moving the layer and turning the canvas (`r.tip`). It is off for people who ask for less motion.
- If boosts or speeds change, check in `tests/race.py` that good drivers win most races and hands-off drivers about half.
- `lite` (0 to 2) simplifies races on slow devices: less distance and a slightly softer picture. Touch devices start at 1. `paceRace()` raises it and it is remembered in `stinky-skunk-lite`. `steady()` evens out the time between frames.
- The skunk's back comes from `rider()` / `riderPic()`, which reuses photographed poses. Kart and driver models are `k-...` in `props3d.js`, with `flatKart` and `flatSide` as the flat versions. `keep` stops pictures being retaken as things get closer.
- Test: `python tests/race.py` runs 60 fast practice races with good, wild and hands-off drivers, then checks touch, pick-ups and the prize.

### Grand Prix
The top button on the track screen: the five tracks in a row (`gpGo()`), points after each (`PTS`, `gpScore()`), a table (`S.scores`), then a podium and trophies (`S.cup`). Works with one or two players.
- Everyone gets points and a trophy: gold, silver, bronze, or the green stinky trophy for 4th and below. Keep it that way: nobody loses.
- `sv.gp` is the one being played, so closing the game keeps it. `grand` is 1 only while racing in it; picking a single track sets it to 0, so that race doesn't count. Leaving a race early means doing that race again.
- With one player the rivals get a little harder each race (`hard` in `pack()`), so good drivers win most cups and hands-off drivers only a few. Rivals also swap pace each race.
- Models `cup0` to `cup3` are in `props3d.js`, with `flatCup()` for no 3D. `racer()` stands anyone on the ground, using `feet()`.
- Test: `python tests/gp.py`.

### Two players on one tablet
`1 player | 2 players` on the track screen sets `sv.duo`. Brooks has the left (or top) half, Dadda the right (or bottom), whichever way the tablet is held, against three rivals.
- `r` holds what is shared (rivals, things on the road, countdown). `r.seats` has one object per player, inheriting from `r`, with that player's own `p`, `gear`, `lap`, `pl`, `end` and clothes. With one player there are no seats.
- `seat(q, fn)` runs `fn` as that player: `r`, `W`, `H`, `KID` and `sv.wear` are swapped, `vw` is set, and `save()` waits until they are swapped back. `btn()`, `puff()` and `word()` turn half-screen positions into real ones.
- `up()` = countdown, then `drive()` each player, `pack()` the rivals, `meet()` what each player hits. `draw()` calls `view()` for each half. `layer(i)` gives each half its own sky and road.
- Whoever is far behind goes a little faster. A finger belongs to the half it first touched. Keys: A, D and W for Brooks, arrows and Space for Dadda.
- Test: `python tests/race2.py`.

## The yard and its games
The Yard button on the pet screen opens `yard`: a drawn garden where you tap what to play (`YARD` lists the spots). All of it sits between the `yard games start` and `yard games end` comments in `index.html`. Nobody can lose any of these games.
- Yard layout: `YF` (fence) and `YT` (things in it), in feet. Keep it rough and made for play: never add an address, street, town, real measurements or photos.
- Gold mine: `camp` (level, upgrades `UP`, golden trash shelf), `levels` (the map) and `mine`. See below.
- Mower (`mow`) and ice machine (`ice`) are the same code, `Clean`: a top layer is rubbed off a clean one, and `m.st` keeps track of the squares. Let go and it drives itself (`cleanPath()`), so it always finishes.
- `hockey`: one or two players, first to 5 (`GOALS`). Positions are `l` along the ice and `c` across; `place()` turns them into the screen. A finger belongs to the half it first touched. A puck nobody plays goes back to the middle. No real team names, logos or adverts.
- `stick()` is the shared thumb stick (or arrow keys), `stand3()` draws him facing any of 16 ways, `endCard()` is the finish card, `pic()` draws a model or its simple version in `PLAIN`.
- A job in `warm` can run after the player has left that game, so it must not read `m`. Reading it once froze the game.
- Models are in `props3d.js`: `y-...` from above (`y-mow` and `y-zam` have 16 directions), `u-...` upright, `gt0` to `gt8` golden trash.
- Test: `python tests/yard.py`.

### The gold mine
Seen from above, in the dark. Brooks first asked for three monsters only, then for many more levels, more variety, different bad guys and a bit harder. 50 levels: 10 caves (`ZONE`) of 5. It carries on after 50, starting from the first cave with tougher bad guys.
- `ZONE` row: colours, `foes` (who lives there), `boss`, `mix` (what fills the rooms), `open` (how often two rooms become one), `ice` (slippery), `vent` (holes that puff on and off). `DECO` draws small things on its floor.
- Each cave has the same five jobs in order (`JOBS`, `jobOf`): find the chest, find the key, 3 stars, bonk everyone, boss. The chest stays locked until `open()` says so. If nobody has been bonked for a minute on "bonk everyone", it opens anyway, so he can never be stuck.
- `digMine(n)` builds a level and must always leave a dry way to everything needed.
- Bad guys: one row in `MON` each (speed, bonks needed, how far they see, `atk` dash or throw), special behaviour in `monsters()`. They show a ! before attacking. The first three have their own models; the rest are lists of shapes in `FOES` (`props3d.js`), used for the 3D, block and flat versions, so a new one needs a row in `FOES`, one in `MON` and its name in a `ZONE`. Goofy, never scary, our own designs.
- Bosses are the same models, bigger, with a crown. They stay hurt when he goes back to the start, so everyone beats them in the end.
- No hearts left: back to the start, and up to 10 gold drops where he was. Nothing else is lost.
- Stars: 1 for finishing, 1 for never going back to the start, 1 for being hit less than twice. Kept in `mine.st`; `mine.at` is the level picked, `mine.lvl` the furthest reached.
- How hard it is: number of bad guys in `digMine`, their toughness and speed in `foe()`.
- Test: `python tests/mine.py`, then `python tests/mine.py walk 1 17` (and 18 34, 35 51), which prints how often a robot is hit in each level. The robot never dodges; it goes back to the start 0 to 2 times on most levels. Keep it about there.

## The arcade games
The Games machine in the yard opens `arcade`, a menu of five games (`ARC`), between the `arcade games start` and `arcade games end` comments in `index.html`. The family asked for games in the style of famous ones. Borrow that kind of play only: names, characters, levels, art and sounds are all ours, and must stay that way. Nobody can lose.
- Shared: `arcWin()` gives 1 to 3 stars and opens the next level, `ctl()` and `drawCtl()` are the run and jump buttons (left half steers, right half jumps; arrows and Space work too), `dice(n)` makes level `n` the same every time, `SCAPE` has the ten places for the others (`maze` uses the mine's `ZONE`), five levels each.
- The family asked for extra levels to keep Brooks interested. Each game has a map of 50 (`arcmap`), and carries on after that. Every 5th level has a boss or giant and, the first time, gives something to wear he doesn't own yet, or extra gold once he has everything.
- New things arrive as he goes, so there is always a surprise ahead. `maze`: lights off, fast and giant levels (`kind`). `hop`: trampolines from 11, falling bridges from 16, puffing holes from 21, icy ground in Snow Hill (not on moving platforms, or he slides off). `zoom`: sticky goo from 6, rocks 11, giant loops 16, spring chains 21, flying gangs 26. `fly`: moving pipes from 6, bad guys on balloons 11, fans 16, squeezing pipes 21, long pipes 26. `slide`: clouds 6, ponds 11, speed pads 16, sticky hilltops 21, bad guys 26. The level that starts one always shows it first and says so.
- `maze` (Munch Maze): swipe to turn. `mazeGrid()` makes a maze with no dead ends. Big stinky trash lets him chase the bad guys. Crumbs stay eaten when he is caught. Turning a moment late still counts; without that it felt broken. Each time his hearts run out, the bad guys get slower.
- `hop` (Pipe Hop): `hopLevel()` joins pieces from `parts`. He can jump 3 squares up and about 4 across, so never make a hole more than 3 deep. One glowing pipe leads to a secret room. The boss needs 3 jumps on the head, 4 from level 30. Burger: bigger, and takes one bump. Spray can: squirts by itself.
- `zoom` (Stinky Zoom): the ground is a smoothed line (`pt`, `gd()`), with loops, boost pads, springs and planks. A bump only scatters some gold. At top speed he knocks bad guys over.
- `fly` (Toot Fly): each tap is a toot that pushes him up; `flyLevel()` places the gaps. A pipe costs a heart and he flies on; the ground only bounces him. Out of hearts: back three pipes, and every gap gets a little wider (`gap()`). A can of beans is a super toot that smashes pipes. The boss throws a can as every third thing, and each one caught hits him, so he can always be beaten. The spot `p.x, p.y` is his middle: keep the drawing centred there or near misses feel unfair.
- `slide` (Belly Slide): hold to be heavy and dive, let go to be light and fly off the next hill. This is what the family meant by "flappy bird"; `fly` was built first and stays. He never stops, so even with no touching every level ends. Landing along a downhill counts as a good slide, three make a super slide. `want()` is what a good player would do: it drives the HOLD and LET GO hints (levels 1 to 3) and the test robot. The boss runs ahead and comes back in front if passed, and the hills go on until he is beaten. Being late only costs a star. `hillGround()` draws the hills for `zoom` too.
- Bad guys are the ones from the gold mine (`foePic`, `MON`), so a new one there can be used here too.
- Test: `python tests/arcade.py`, then `python tests/arcade.py play maze 1 50` (or `hop`, `zoom`, `fly`, `slide`; for `slide` add `late` or `never` for a slow or hands-off player), where a robot plays the levels with the real rules. It must be able to finish all 50; run it after any change to levels.

## The house you walk around in
`home` opens from My house on the pet screen, the door in the yard and the road. `Go outside` leads to the road. All of it sits between the `the house start` and `the house end` comments in `index.html`. It is separate from `house`, the room grid used in a level.
- Seen from the side. Tap or hold the floor and he walks there (or use the arrow keys); tap a thing and he goes and uses it. Nothing can be lost.
- `HOME` has the four rooms: `down` (stairs, lounge and kitchen in one long room, with the bathroom and bedroom doors at the top of the stairs), `beda`, `bedb`, `bath`. `x` runs along the room, minus `y` is up from the floor line, `d` is how far he stands from the wall. `gnd()` is the floor height, which is where the stairs are.
- In each room: `paint` is the still picture, made once by `homePic()`; `live` and `over` are what moves behind and in front of him; `fu` is furniture `[piece, x, d]`; `th` is what can be used, made with `bb(x, y, w, h, action, options)`. `n` gives it a name tag, `door` makes a door swing first, `i` acts at once without walking there.
- Furniture is one list, `FURN` in `props3d.js`, used for the 3D models (`h-...`), the block ones and the flat drawings, so a new piece only needs adding there.
- `hm` remembers where he is, what is switched on and the trash left to find (`litter()`). It is not saved.
- `homeVisit('bath','shower')` plays rooms and comes back to the house: `from` says where to return.
- Keep the layout and sizes made for play. Never add an address, real measurements, photos or family details, here or in comments.
- Test: `python tests/home.py`.

## Buying food in the kitchen
`snack` opens from the fridge in the walk-around kitchen (`Buy food`) and from the `Buy food` button on the eating screen when that was opened from the pet screen or the house. Brooks asked for it: press an arrow to see different foods, buy one, and he eats it. It sits between the `the food shelf start` and `the food shelf end` comments in `index.html`.
- `SNK` has one row per food: picture, name, price, what it does to him (`toot`, `burp`, `cold`, `hot`, `hop`), crumb colour. A new food needs a row there and its shapes in `FURN` (`props3d.js`, `fd-...`), used for the 3D, block and flat looks.
- The first food is free, so he can always eat something. Keep one that is.
- `sv.snack.have` is what he has bought and not eaten, `sv.snack.ate` the foods he has tried. Trying them all pays 30 once. Don't rename a picture id, or it is forgotten.
- Test: `python tests/snack.py`, or with `tall`, `wide` or `flat` for one shape.

## The road of houses
`Our road` on the pet screen, and the front door of the house, lead to a road with our house in the middle and six neighbours. It sits between the `the road start` and `the road end` comments in `index.html`, and is built on the walk-around house: `road` and each neighbour's home are more rooms in `HOME`.
- `FR` has one row per house: where it stands, `ex` (paints the outside), `dr` (its front door), `who` (who lives there). Tap a house, or its picture in the bar at the bottom (`roadBar()`), and he goes in.
- To add a neighbour: a row in `FR`, a room in `HOME` with the same name, furniture in `FURN`, and a wider `road`. The bar and the count of stars follow by themselves.
- Every thing with a `u` in a neighbour's house is a surprise, counted once by `foundIt()` and kept in `sv.road`. Finding all in a house: 20 gold and a star over its door. All six houses: something new to wear. Don't rename a `u`, or it can be found twice.
- On the road: the garage opens the races, the gate opens the yard, and trucks and cars go past (`CARS`) and answer a tap.
- It is night on the road when it is night outside (`DAY()`).
- Our house is drawn roughly from the outside. Never add a house number, street name, address or photo.
- Furniture pictures are big. `needs()` lists what each place uses, and `hold()` keeps only the road and the last two houses: keeping them all took nearly four times the memory and could crash a tablet. `knock()` shows "Knock knock!" while missing ones are taken, instead of freezing. Don't take them on the pet screen: it made poking him jerky.
- Test: `python tests/road.py`, or with `tall`, `wide` or `flat` for one shape.

## One round of play
`pet` -> `street` (eat trash, spray mobs) -> `house` -> 7 rooms in order: `eat`, `bath`, `wash`, `toilet`, `shower`, `bed`, `video` -> `win` (free clothing item) -> next `street`.
`closet` (dress up) opens from the title, the pet screen and the house. The bath turns stinky on purpose: that is why the shower comes later.

## How the code works
- Coordinates: the view is at least 400 wide and 700 tall in game units. `W` and `H` are the current size, `sc` the scale. Position things from `W` and `H`, not real pixels.
- Scenes live in `S`. Each can have `init()`, `up(dt)`, `draw()`, `tap(p)` and `drag(p)`. Switch with `go(name)`, which also saves.
- `btn()` draws a button and makes it tappable for that frame. Pass `main` as the last argument to let Enter press it.
- Drawing helpers: `E` ellipse, `R` rounded box, `P` SVG path, `T` text, `at` move/scale/rotate, `star`, `coin`. `K` is the dark outline colour.
- `q` is the street level's state. `m` is the current mini-game's state.
- `done(text)` finishes a mini-game; `endTick(dt)` then moves to the next room.

## Where to add things
| To add | Change |
|---|---|
| Level | A row in `LV`. `kind` picks the scenery in `scenery()`; `boss:1` adds the truck. `lv()` has the number 5 fixed in it, so change it to `LV.length` |
| Mob | A model in `props3d.js` and a flat drawing in `MOB` (same name), then its name in a level's `mobs`. By default it chases the skunk. Special behaviour goes in `S.street.up` (see `raccoon`, `truck`) |
| Trash | A model `trashN` in `props3d.js` and a flat drawing in `TRASH`. The numbers `*6` and `%6` assume six kinds |
| Power-up | A model in `props3d.js` and a flat drawing in `POW` (same name), a label in `PNAME`, its effect in `S.street.up` |
| Clothes | A row in `ITEMS` (`[id, name, price]`) a 3D model in `MAKE` (`skunk3d.js`) and a flat drawing in `hat()`, `face()` or `skunkFlat()`. The closet shows 8 per tab |
| Fur colour | A row in `ITEMS.fur`, one in `FUR` and one in `FURC` (`skunk3d.js`) |
| House room | A row in `STEPS`, furniture in `F`, a scene in `S`. The house grid is 2 x 4 and full, and step 7 is treated as the last in `S.house` |
| Race track | A row in `KT` to match a new `LV` row, and change the number 5 in `S.karts` and Next track |
| Video | A row in `VID` and a branch in `S.video.draw` |

## Save data
Stored in `localStorage` under `stinky-skunk`: `{lvl, coins, step, own[], wear{hat,face,body,fur,who}, other, mute, quiet, need{food,loo,clean,nap,fun}, kart{track: best place}, mine{lvl, at, pick, boot, lamp, heart, st{level: stars}, got[golden trash]}, arc{maze, hop, zoom, fly, slide: {lvl, at, st{level: stars}}}, road{house: [surprises found], won}, snack{have{food: how many}, ate[foods tried]}, cups[gold, silver, bronze, stinky], gp{i, duo, pts, last} (only during a Grand Prix), look, duo, seen}`. `step` 0 is the street, 1 to 7 the rooms. Don't rename the key or existing item ids, or saved clothes and progress are lost.

Per-frame effects belong in `up(dt)` and must use `dt`, so they run the same on 120 Hz screens.

## Known gaps
- On a basic laptop the game runs at about 60 frames a second at tablet size and 40 to 60 at sharp phone size; speed on the family's tablet is not known yet.
- Tested only in Chromium, at phone and tablet sizes, upright and sideways. Not yet tried on a real iPhone, iPad or Android tablet.
- The camera copycat is tested with a pretend person only, not a real one, and not on a phone or tablet.
- Talk is tested with a pretend microphone only. It needs the hosted (https) copy, and some kids' browsers may block the microphone; the skunk then says so.
- Keyboard: arrows and Space work on the street and in races, left/right in the shower, Enter for main buttons. The other mini-games need touch or a mouse.
- Spoken instructions use the browser's speech and may be silent in some apps.

## Hosted copy
The live game is https://sclewismb.github.io/stinky-skunk/ (GitHub Pages, public repo `sclewismb/stinky-skunk`, served from `main`). Pushing to `main` publishes it, so raise `CACHE` in `sw.js` first.

An older copy, not used by the family, is at https://claude.ai/artifact/YMPEohK4nj7Y5sCAAkYcCZ (private to its owner). Changes here do not update it. The `window.claude.hot` lines near the end of the script only matter there and do nothing elsewhere.
