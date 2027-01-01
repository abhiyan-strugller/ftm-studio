# Production prompt: "The only light is electricity"
Make an 85-second vertical film (1080x1920, 30 fps) that goes inside a bank card during ONE coffee payment, and comes back out. It is a macro film: the viewer is smaller than a grain of salt. Everything is modelled, lit, drawn and scored in code. Nothing borrowed.

**Rule of the film:** the chip has no power of its own, so the picture has no light of its own. Where electricity flows, it glows. Where it stops, it goes dark. The film starts and ends on the same dark gold plate.
**World:** coral-red plastic with a fine grain, bare copper wire, a brushed gold plate, gold wires as big as bridges, and silicon that is a city at night: dark polished towers with lit windows, straight streets of light, a rainbow sheen that slides over the roofs and the mirror-dark ground when the camera moves (colour ramp on the viewing angle, not glass). `code/chipset.py` already builds this city, the gold plate and the wires. Outside: a walnut café counter at night with one weak cool rim light, so dark shots stay readable.
**Colours carry the story:** copper-orange = power. White = the price. Magenta = the random number. Lime = the counter. Violet = the secret key. The code is woven from white, magenta, lime and violet. The stripe has no colour at all.
**Must not look like:** the cash machine (dark steel, cyan) or the gold vault (gold on blue steel).

## Shots
Times are estimates from the word count (from shot 10b on they move about 3 s later, and shots 17 and 18 changed places); the finished voice decides. "Pics" = rendered pictures. D = one picture per film frame, 3 = every third frame, and so on.

| # | Time | Line | Picture: cause and visible effect | Camera | On screen | Pics |
|---|---|---|---|---|---|---|
| 1 | 0-4.2 | l1 | **Restricted access.** The gold plate fills the frame, already cracked open in frame one, orange light bursting from its engraved lines. A thin red line runs once around its edge. The pads slide apart along those same lines, like a hatch. Under it: the glowing chip city | Straight down, then falls through the hatch and tilts to the skyline | Small sign "RESTRICTED ACCESS" with "our animation". **15.6 billion** huge from frame one with "tiny computers" right under it, so it works with the sound off. Then "almost 2 for every person on Earth" | 60 (D while the pads move, then 4) |
| 2 | 4.2-9.0 | l2 | On "No battery" the districts switch off one after another, back to front. The last window dies on "off". Cut to the closed plate, asleep | First straight up through the closing plate until the whole card lies there with the gold plate between title and captions; then the city from inside | "no battery", then a small power symbol fading out | 45 (3) |
| 3 | 9.0-12.2 | l3 | The coral SPECIMEN card slides across the counter past a coffee cup to a small reader. The reader's screen lights up and lights the cup | Low, on the counter, sideways glide | reader screen: $4.50 "our example" | 32 (3) |
| 4 | 12.2-15.3 | l4 | The card stops 2 cm above the reader. Orange rings rise from the reader and pass through the card. The first ring that crosses makes the card's edge glow | Side view at counter height, slow push in | tags: reader, magnetic field. "about 4 cm" | 24 (closed loop) |
| 5 | 15.3-19.2 | l5 | The card's top layer lifts off like a lid. A copper wire loops around inside, five turns. The rings turn into an orange pulse that races along the wire to the chip, and district after district lights up | Three-quarter macro, chases the pulse, ends above the city | tag: antenna wire | 60 (D while the pulse runs, then 3) |
| 6 | 19.2-22.3 | l6a | Front of the card, standing up. A plug with matching pins comes in from the reader's slot and touches the gold plate: each pad it touches lights up with its name | Frontal, slight orbit | tags: power, reset, clock, ground, data. "used when you insert the card" | 32 (3) |
| 7 | 22.3-25.8 | l6b | The plate turns over. On its back, the black resin drop is sliced open: a small flat chip with gold wires arching to the pads. The rainbow sheen runs over it | 180 degree turn, then macro dive | tags: the real chip, gold wires. "just a few millimeters wide" | 40 (3) |
| 8 | 25.8-29.3 | l7 | Two light parcels roll over a gold wire like cars over a bridge into the city: a white one, then a magenta one whose digits tumble until it lands | Follows the parcels at bridge height | $4.50 (white), 5D 2A 90 E7 (magenta) "random" | 40 (3) |
| 9 | 29.3-34.2 | l8 | A lime counter tower clicks from 417 to 418. Beside it a violet block with no doors. Its light shines up from inside, but a beam that tries to leave stops at the wall | Quarter orbit from tower to block | "payment no. 418", tag: secret key, "stays inside" | 45 (4, D for the click) |
| 10a | 34.2-37.0 | l9a | All four colours run through the streets into one round square, twist into one cord, and the cord prints a code | Straight above, turning, then a fast rise | the 16-character example code | 45 (2) |
| 10b | 37.0-40.0 | l9b | The printed code shrinks to one bright point. The camera keeps rising: around it lie more points, and more, a sea of points to the horizon. Only ours is lit | One long pull back from the code to the horizon | **1 of 18,446,744,073,709,551,616** "possible codes" | 40 (2) |
| 11 | 37.0-42.2 | l10 | Two equal rooms, seen from above with their tops cut off: left "chip", right "your bank". The same violet key glows in each. The price, number and count arrive in both, two codes appear. The key itself never crosses. Characters lock in pair by pair, then both rooms flash white | Symmetric top view, slow push in | "same key, same math", "match", "simplified: a card network may check for the bank" | 45 (4) |
| 12 | 42.2-45.0 | l11 | The card rises from the reader. The rings let go, the pulse dies, the city goes dark. On the counter the reader's light stays on the coffee | Rises with the card | "off" | 20 (3) + shot 5 backwards |
| 13 | 45.0-50.9 | l12 | Flat grey light. The black stripe seen so close that it is a road. A grey line of characters rolls off it: once, twice, three times, always the same. A blank white card slides in, the same line lands on it. Nothing glows | Low along the stripe, then up | 3 identical lines. "same every time" | 48 (3) |
| 14 | 50.9-53.7 | l13 | Hard cut back to colour: the chip prints three answers, all different, and the counter climbs 418, 419, 420 | Straight above, small turn | 3 different example codes | 24 (loop of shot 10, new text) |
| 15 | 53.7-58.5 | l14 | A stack of 100 grey copied cards stands on the counter. It sinks into the counter until 13 are left. Beside it a second, smaller stack for Canada sinks to 8 | Slow crane down with the top of the stack | **-87%** with dates, then "Canada: -92%" with dates (see script.md) | 45 (2) |
| 16 | 58.5-63.0 | l15 | Two shop counters. Left: a chip reader glows. Right: an old swipe-only box, dark. A paper bill slides in from the bank and stops at the right one | Sideways glide from left to right | bill: "who pays?" "US stores, since October 2015" | 42 (D while the paper moves, then 4) |
| 17 | l16 | l16 | The back of a new card. The black stripe comes loose and slides off like a ribbon. Clean coral plastic is left | Three-quarter, slow orbit | "April 1, 2027: optional on new US Mastercards", "2033: gone (Mastercard plan)" | 40 (2) |
| 18a | l17 | l17 | One card dips to a reader, one slides into a slot, and both wake up orange | Split view, slow push in | "tap" and "insert" | 30 (D for the slide in, 3) |
| 18b | l18 | l18 | Typed digits hop from a glowing phone straight over the dark card to a web page: the card stays black. On "check your statements" a plain list of payments lights up line by line | Top view, then a small tilt | "typed online: chip asleep", "54% of US debit card fraud losses, 2023: card not there", then "check your statements" | 45 (3) |
| 19 | 72.9-77.0 | l19 | From the dark card one orange thread runs over the counter to the horizon, where countless threads cross like a night map. Then they go out, and the dark gold plate lies there, closed, exactly as in shot 2. A first crack of light: loop to shot 1 | Follows the thread, rises, falls back on the plate | "over $4 trillion a day", "next time" | 48 (3) |

**As built (2027-01-01 version, where it differs from the table):**
- 2: the order follows the voice: plate closes and the camera rises over the card ("in your bank card"), then the city loses its lights ("no battery"), then the closed plate.
- 8: both parcels land early and roll on into the street, clear of the wire; wires pass in front of the letters. The digits stop tumbling on "number".
- 11: the two rooms lie one above the other, "chip" on top, "your bank" below, everything in the same place in both.
- 12: the lights start to go on "the chip" and are out on "dark".
- 13: the white strip is empty where the captions are; the example lines fade before they reach them.
- 15: one stack for US shops (100 to 13), one behind it for Canada (100 to 8), camera far enough away that neither touches the big number.
- 16: the paper is short and wide ("who pays?", "fake card ... bill", SPECIMEN) and stops in front of the old box, above the captions.
- 18b: web page on top, phone at the left, dark card at the right; the digits hop from the phone to the page past the card.
- 19: no source line over the last crack of light.
- Captions always stay on one line; a long one is set a little smaller.

Total about 850 pictures as a minimum. This machine is faster than the last one, so use the spare time for more real pictures (see the build notes), first in shots 1, 5, 8 and 10. If time runs short, save first on shots 16, 3 and 17, never on 1, 5 and 10.

## Getting the plate right
Card lying normally (long side horizontal, front up, chip on the left): left column from top to bottom = power, reset, clock, spare. Right column = ground, unused, data, spare. If the card stands upright in the vertical frame, everything turns with it: turned clockwise, power is top right and ground is bottom right. Hang the tags on the pads in 3D, never on screen positions. Pads are about 2 x 1.7 mm on a 2.54 mm grid, the two columns about 7.6 mm apart. In shot 1 the pads open like a hatch: that is our animation, a real plate is glued shut.

## Words on screen
Thin rounded type, printed straight on the picture with a soft dark glow behind it, no boxes. Each number has the colour of its thing (white price, magenta random number, lime counter, violet key). Tags: a dot, a hair-thin line and a small word that stays on the part. Captions word by word, the spoken word in copper-orange. One big idea per shot. All text between y 154 and y 1574. Source and year in small type with each key number. No all-caps except the "RESTRICTED ACCESS" sign.

## Transitions
Through things, not over them: through the hatch (1), up through the plate (2), along the wire (5), around the plate (7), over the wire bridge (8). Hard cuts only for the stripe (13) and back (14). Light going out carries 2, 12 and 19.

## Sound
Key of F major, about 84 beats a minute: soft felt piano, a round warm bass, brushed ticks, and one long electric hum chord that is only there while the chip has power. It drops to almost nothing in shot 2 (a falling hum, then room tone), wakes note by note with the districts in 5, thins out to a dry click loop for the stripe (13), and comes back full in 14. Effects: metal pads sliding, power-down, card on wood, a rising buzz when the field catches, quick copper zip, counter click, code printing as fast soft ticks, two notes that lock into one on "match", stack sinking, stripe peeling. Voice about 10 dB above the music, -14 LUFS, no clipping.

## Honesty
- Card: invented, marked SPECIMEN, no bank or network name, no real logo, number shown as dots. Prices, codes and counts: "example".
- "Simplified 3D model" small on screen all the time. The city is a picture of the chip, not its real floor plan.
- No scene shows how a stripe is copied. The line simply appears on a blank card.

## For the renderer
- 4 cores, no GPU: 3 samples plus denoising, 85 % size, full size only for the plate, the stripe and the silicon close-ups.
- No real glass and no see-through plastic: lift layers off, slice edges, use glowing lines. No steam, no smoke. Always a surface behind the set.
- Glow: light strips on the geometry, bloom added afterwards. District lights as one animated value per block, so shots 2, 5, 12 and 14 share one city file.
- Thin moving lights (rings, pulse, code) are cleaner drawn afterwards in code from the 3D path than in the in-between frames.
