# Start here

1. Unzip this folder somewhere easy to find, such as Documents.
2. Open the `stinky-skunk` folder in Claude Code.
3. Paste the prompt below. Claude Code reads `CLAUDE.md` by itself.

## First prompt

```
This is a finished, playable kids' game. Read CLAUDE.md, then open index.html and play it.

Do these in order, and stop after each one so I can try it:
1. Set up git and commit the game as it is now.
2. Run tests/play.py and tell me if anything fails.
3. Fix the 120 Hz timing and offline font items under "Known gaps".
4. Make it installable on an iPad or iPhone Home Screen: icon, manifest and offline support. Then tell me the simplest free way to host it, and ask me before you put anything online.

Keep it plain JavaScript with no build step.
After that, ask what we want to add next.
```

## Prompts for later

- `Add a new mob: [what it is and what it does]. Put it in [level].`
- `Add a new level: [place]. The mobs are [names].`
- `Add these clothes to the closet: [list].`
- `Use my own drawing for [the skunk / a mob / a hat]. The picture is in the art folder. Remove the paper background first.`
