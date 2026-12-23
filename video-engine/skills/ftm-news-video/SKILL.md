---
name: ftm-news-video
description: Use when making a Follow the Money NEWS video: find today's most important money alert, fact check it, write a human script and a new prompt, build an animated news reel.
---
# FTM news video
Read video-engine/FEEL.md and PRODUCTION.md too.

## Pick one story (today's)
US money, markets and big stories that hit ordinary people's money; politics only if clearly not sensitive. Choose the most important alert or emergency that happened or broke today (morning run: overnight and yesterday evening too). Order of importance: direct hit on many people's money (recall with a cost, fraud wave, bank or payment outage, rate, prices, jobs, pay, rent, debt) > big market move > big company story. Different story from the other news video of the day and the last 3 days.
Leads: web search, official releases, and the newest "ftm-x-scout" file in Google Drive. X is only for finding. Nothing from X is used until a reliable source confirms it.

## Check
Every number at the original source (agency or company release) or two solid outlets. Say what period it covers. Check the meaning too: "spending up 6%" is not "buying 6% more" when prices rose. Unconfirmed: do not use.

## Script (about 35 s, longer is fine if it needs it)
Talk like telling a friend: short sentences, no report language. 1) hook 2) what happened 3) what it means for you 4) a question. A small source badge on screen for every claim.

## Visuals: REALISTIC (Abhiyan, 2026-12-23; news only)
News must look real, like a real camera shot, in BOTH the background and the main subject. No miniature worlds, snow globes, toy or fantasy machines, mascots or cartoon look.
- `sh video-engine/realism/setup.sh`, then make each scene with `realism/photo.py` (about 4 minutes a shot; 6 to 8 shots). Start it early and write code while it runs. It must not run at the same time as the voice model (memory).
- One clear main subject per shot, everyday real things and places tied to the story (pump nozzle, grocery shelf, mailbox, bank card reader, suitcase at a gate).
- Look at every picture full size. Reroll with a new seed or prompt anything warped, too dark, or with garbled signs.
- Make it move: `realism/move.py` (depth camera move), plus real-looking effects that fit (rain, snow, haze, light flicker, focus pull). A 3D object may be added only if it looks photographed.
- All words, numbers, source badges and captions are drawn in code on top. Never ask the picture model for text.
- Honesty: no people's faces, no real brands, logos, airlines or company names on objects, no fake documents or app screens made to look real, and never a scene that could pass as real footage of today's event or of a named place (no invented disaster shots). Keep a small "AI illustration" tag on screen for the whole video.
- Loop back to the first frame when it works.

## Time: publish within 55 minutes of starting
Research and script 12 min. At most 5 generated shots (about 22 min); reuse a shot with a new crop or move for extra scenes. Voice 7 min. Compose with OpenCV at 30 fps and encode 8 min. No long Blender renders. If running late, drop to 4 shots; never skip the fact check.

## Voice: REALISTIC (news only)
Qwen3-TTS "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", speaker Ryan, bfloat16, instruct "A real news reporter speaking to one viewer. Natural, grounded, confident and clear. Conversational pace with small breaths and pauses. No announcer voice, no excitement overacting." Make line by line, re-roll flat or robotic lines. Kokoro only if Qwen fails, and say so in the report.

## Caption
Hook line, 2-3 short facts with sources, what it means, one question, 3-5 hashtags, "Educational only - not financial advice."
