# Wi-Fi Bulb Holder

A slim adapter that makes any lamp a Wi-Fi lamp. It plugs into your bulb holder, and your lamp plugs into it. Switch it from a phone, set timers for each day of the week or for sunset, or start a countdown. It also works with [Boodskap](https://boodskap.io), an IoT platform, from anywhere.

Inside is our own small circuit board with an ESP32-C3 soldered on it. Its electronics cost about ₹770, where a ready-made module costs about ₹3,700.

| The adapter | In use |
|---|---|
| ![The slim white adapter with a B22 bulb cap on top and one blue ring](docs/images/closed.png) | ![The adapter hanging in a bulb holder with an LED lamp in it](docs/images/in_use.png) |

| The circuit board, 38 × 47 mm | The finished board |
|---|---|
| ![Front of the board with the supply and the relay, and back with the ESP32-C3 and the small parts](hardware/pcb/images/pcb.png) | ![The finished board seen from an angle](hardware/pcb/images/pcb_assembled.png) |

50 mm across, 122 mm long without the bulb cap, about 170 g. For B22 bayonet holders, 230 V, **at most 2 A**.

> [!NOTE]
> This is an open-source prototype, shared for you to build, learn from and improve. The programs are tested on a computer, and trying them on real boards is the next step. Please review the design for your own needs and use it at your own discretion. If you build one, we'd love to hear how it goes.
>
> This product works with mains power or safety. Have a qualified person check it before use, and don't rely on it as your only protection.

> [!CAUTION]
> **There are 230 V on this circuit board and inside this printed case.** Mistakes can give a deadly shock or start a fire. The board, the case and the program are our own design. They are not certified, and nothing has been made, wired, heated or tested for electrical safety yet.
>
> - **Have a qualified person review the board before you order it.** The same person builds it, checks it, and does the first test.
> - **"Off" does not mean safe to touch.** Switch the wall switch off before you change the lamp. [Why](#why-off-is-not-safe)
> - **Never connect a computer to the board while it has 230 V.** The USB holes are for the table, with the mains unplugged.
> - **You don't want mains on a home-made board?** [`with-shelly-module`](with-shelly-module) is the same adapter with a closed, bought module.

## What may be plugged in

**LED lamps, up to 2 A (460 W) by the holder's rating.** In real life that is one lamp of a few watts.

Never use it for:

- heaters, irons, motors, fans, or anything through a bulb-to-socket adapter. A bulb holder is made for 2 A, and 10 A would overheat it
- old filament lamps and halogen lamps. They heat the adapter from below
- medical equipment, or a light that someone's safety depends on
- closed or metal lampshades, bathrooms, places with steam, or outdoors. It needs dry, moving air, and it has no earth
- a circuit with a dimmer or an electronic wall switch

For bigger loads there will be a separate Wi-Fi wall socket switch for up to 10 A.

## What it does

- **Phone page** from the adapter itself. No app or account needed, and it works without internet.
- **Timers** for each day of the week, at a time or at sunrise or sunset. They run in the adapter, so your phone can be off.
- **Countdown,** such as "on now, off after 45 minutes", and an optional limit that always switches off after so many minutes.
- **Remote control** from the phone page at home, and through [Boodskap](#from-anywhere-with-boodskap) from anywhere.
- **Your wall switch still works.** When the power comes back the lamp comes on, as you expect of a lamp.
- **Protection:** a 2 A fuse, a part that takes voltage surges, a program that switches off when it gets too hot inside, and a thermal cut-off that needs no program.

![The phone page with a large on and off button, a countdown and a list of timers, and beside it the settings](docs/images/phone_page.png)

## How it fits together

![Cutaway of the adapter in a bulb holder, with an LED lamp in it](docs/images/cutaway.png)

![Exploded view of the adapter with every part named](docs/images/exploded.png)

The pictures are drawn from the 3D model. Small details on the bought parts are simplified, and the wires are not drawn.

### The circuit

| Part | What it does |
|---|---|
| **HLK-PM01** | A sealed supply that makes 5 V from 230 V. Its two sides are isolated from each other |
| **Omron G5NB** or Hongfa HF46F-G relay, 5 A | Switches the lamp |
| **ESP32-C3-WROOM-02** | Wi-Fi, timers, the phone page. A ready-made radio module with its own antenna |
| 2 A slow fuse and varistor | Too much current, and voltage surges |
| Heat sensor | Tells the program how warm the board is |

Everything with 230 V is at the lower end of the board. At least 6.4 mm lie between it and the low-voltage side, measured over the surface, and the design rules of the KiCad project check that. The back carries only small parts, so a board maker can solder them in one pass. The supply, the relay, the fuse and the varistor are soldered by hand.

The board has no meter, so the phone page does not show watts.

### What happens when something fails

| What happens | What the design does |
|---|---|
| Too much current | The fuse opens. It is a slow one, so a little over 2 A can take long |
| **A short circuit** | The fuse opens, together with your house's breaker. The fuse alone can only break 100 A, so the breaker has to be 10 A or less |
| It gets too hot | The program switches off at 75 °C on the board, and only allows "on" again below 60 °C |
| The heat sensor breaks | The program switches off and stays off |
| A part fails and keeps heating | The one-shot thermal cut-off opens the circuit for good. The adapter is then waste |
| The Wi-Fi or the internet fails | Timers go on by the board's own clock. After a power cut it needs the internet once to get the time |
| The program hangs | It restarts by itself within 15 seconds. The lamp then comes on |
| **The relay sticks** | **It can't switch off.** Use the wall switch |

### Why "off" is not safe

A bayonet lamp goes in either way round, and so does this adapter. In one of the two positions the relay switches the neutral wire and not the live one. The lamp is off, but its contacts are still live.

## Parts and cost

About **₹1,400** for one, of which the electronics are about ₹770. The [version with a bought module](with-shelly-module) costs about ₹4,400. Prices are for single pieces in India in 2026, with tax where a shop named it. Those marked "est." are our estimates.

| Electronics | About ₹ |
|---|---|
| ESP32-C3-WROOM-02, 4 MB. **-N4** is the cheap one, **-H4** stands more heat (105 °C) | 313 |
| HLK-PM01 supply, 5 V 3 W | 188 |
| Relay, Omron G5NB-1A-E DC5 or Hongfa HF46F-G/5-HS1 | 100 (est.) |
| Fuse T2A 250 V, Eaton SR-5H-2A-AP, and varistor 07D471K | 25 (est.) |
| 3.3 V regulator, transistor, diode, heat sensor, resistors, capacitors | 45 (est.) |
| Bare board, two layers, 38 × 47 mm, when you order a few | 100 (est.) |

| Everything else | About ₹ |
|---|---|
| B22 pendant bulb holder, plastic, 2 A 250 V, ISI mark, about 38 mm across, with a shade ring | 40 |
| B22 bulb cap, the metal end of an LED lamp, 22 × 25 mm. Sold to lamp makers, in packs | 5 |
| Thermal cut-off, one-shot, 94 °C or a little higher, 250 V, 2 A or more, with two crimp sleeves | 40 (est.) |
| Insulating film, polypropylene or polycarbonate, UL 94 V-0, 0.4 to 0.5 mm, a piece of 46 × 155 mm. Formex GK is one | 30 (est.) |
| Wire: 0.75 mm², PTFE insulated, 300 V or more, 1 m. Glass or silicone sleeve | 120 (est.) |
| 3 **nylon** screws M2.5 × 4 mm, countersunk (ISO 7046) | 20 (est.) |
| About 90 g of flame-retardant polycarbonate (PC-FR, UL 94 V-0), and 2 g of blue TPU | 380 (est.) |

- The full list with every part is in [`wifi_bulb_board_parts_list.csv`](hardware/pcb/fabrication/wifi_bulb_board_parts_list.csv).
- **Compare the relay's drawing with the board before you order.** The board is drawn for the Omron part. We did not check pin by pin that the Hongfa part is the same.
- **Cheaper still:** an ESP-12F module saves about ₹200 more in Indian shops, but it has no USB and stands less heat. Supplies without isolation are cheaper too, and we advise against them.
- **Nylon screws,** so that no metal goes from the inside of the case to its outside. They must not be longer than 4 mm.

## The circuit board

Everything is in [`hardware/pcb`](hardware/pcb): the KiCad 9 project, the [Gerber files](hardware/pcb/fabrication/wifi_bulb_board_gerbers.zip), [parts](hardware/pcb/fabrication/wifi_bulb_board_parts_list.csv) and [placement](hardware/pcb/fabrication/wifi_bulb_board_placement.csv) lists, the [circuit diagram](hardware/pcb/fabrication/wifi_bulb_board_schematic.pdf), an [assembly drawing](hardware/pcb/fabrication/wifi_bulb_board_assembly_drawing.pdf) and a [paper template](hardware/pcb/fabrication/wifi_bulb_board_paper_template.pdf) to try the fit.

Order: 2 layers, 1.6 mm FR-4, 35 µm copper. KiCad's electrical and design rule checks report no errors. The board is not made or tested, and **it needs a qualified review before you order it.**

1. Let the maker solder the small parts and the ESP32-C3 on the back, or do it with solder paste and hot air.
2. **Program it now,** before anything with 230 V is connected. See [Setting it up](#setting-it-up).
3. Solder the fuse, the varistor, the relay and the supply on the front. The supply fits only one way round.
4. Wash off the flux and look at every joint, most of all between the 230 V side and the rest. A coat of insulating varnish helps against moisture. Keep it off the antenna.

## Printing

> [!TIP]
> Measure the holder, the bulb cap and the board before you print. If yours differ, change `holder_d`, `skirt_d` and `shade_ring_d` in [`cup.part.txt`](hardware/source/cup.part.txt), `cap_bore` in [`body.part.txt`](hardware/source/body.part.txt), and `slot` in [`cradle.part.txt`](hardware/source/cradle.part.txt).

| File in [`hardware/stl`](hardware/stl) | Material | Walls | Infill | Supports |
|---|---|---|---|---|
| `body.stl` | PC-FR, warm white | 8 | 100 % | no. Open end down |
| `cup.stl` | PC-FR, warm white | 5 | 60 % | only in the recess for the shade ring |
| `cradle.stl` | PC-FR | 4 | 60 % | no. Ring down, with a wide brim |
| `ring.stl` | TPU, blue | 3 | 100 % | no |

[`plate_1_pc.3mf`](hardware/plate_1_pc.3mf) and [`plate_2_tpu.3mf`](hardware/plate_2_tpu.3mf) hold the parts lying the right way, and [`wifi_bulb_holder.step`](hardware/wifi_bulb_holder.step) is for a CAD program. Print slowly in 0.2 mm layers, in a warm, closed printer.

**Do not use PLA or PETG.** They get soft in the heat of a lamp. ABS holds the heat, but ordinary ABS burns easily, so take a flame-retardant kind.

### Will it hold?

We simulated the parts in polycarbonate at 60 °C, with a target of 3. The number says how many times the load a part would carry before it gives way.

| Load | Times |
|---|---|
| A knock of 30 N (3 kg) from the side at the lower end | 3.05 |
| A pull of 60 N (6 kg) on the lamp | 13.8 (cup), 30.5 (body) |
| 0.5 kg hanging on it for ten years | 109 |

These are estimates and not tests of a printed part. The neck is the weakest place. The crimped cap, the screws, falls and your old bulb holder were not simulated. Use lamps of less than 200 g.

## Wiring

![Wiring diagram: bulb cap, thermal cut-off, circuit board and bulb holder](docs/images/wiring.png)

Also as a [PDF to print](docs/wiring_diagram.pdf).

| From | To |
|---|---|
| Bulb cap, contact 1 | Thermal cut-off, and from there to **L IN** |
| Bulb cap, contact 2 | **N IN** |
| **LAMP OUT** | Bulb holder, contact 1 |
| **N OUT** | Bulb holder, contact 2 |

Solder the wires into the holes, from the front, with no loose strands. **Crimp the thermal cut-off and never solder it,** because the heat would open it. Lay it between the supply and the relay, in its own sleeve.

## Putting it together

For a qualified person, on a table, with nothing plugged in anywhere.

1. Try all parts together without wires. The board slides into the cradle from above, and the parts must not press against anything.
2. Clamp the bulb holder in the cup: skirt through the hole from above, shade ring from below.
3. Pull two wires, about 200 mm long and in a glass sleeve, through the neck of the body. Lead them through the two contacts of the bulb cap, solder them there, and cut them off. Pull the wires straight, so that they can't touch each other or the metal shell inside.
4. Push the cap onto the neck up to its foot. Press at least six dents into it with a blunt punch, right over the groove, 9 mm above the foot. Pull with 6 kg: it may not move or turn.
5. Roll the film into the body, up to the ceiling, with at least 10 mm of overlap. It snaps in behind a small step. The overlap goes to the side where the ESP32's antenna is not.
6. Crimp the thermal cut-off into the wire from contact 1. Lead both wires, in their sleeve, down the front of the board on the relay's side, away from the low-voltage parts. Solder them to L IN and N IN.
7. Solder two wires of about 60 mm to LAMP OUT and N OUT. Push the board into the cradle. Lead the wires through the cradle's ring to the bulb holder, connect them, and close its cover.
8. Fold the wires away and push everything into the body. The cradle stands on the cup's edge. No wire may lie between the cup and the body, or against the antenna.
9. Cut threads into the three holes with a steel M2.5 screw. Then fit the nylon screws, until their heads are below the surface.
10. Stretch the blue ring into its groove. It covers the screws.

### Tests before the first use

For the same person, before anyone else may use it:

1. **With a meter:** the wires are joined as in the table, contacts 1 and 2 of the cap are not joined, and neither has a connection to the cap's shell. Between L IN and N IN there is no short circuit.
2. **Insulation:** wrap the case in foil, up to the cap. At 500 V DC between the foil and both contacts together, at least 7 MΩ. The same between the cap's shell and both contacts.
3. **First power** behind a 30 mA earth-leakage switch (RCCB) and a breaker of 10 A or less, in a test holder on the table, with one LED lamp.
4. **Heat:** let it hang the way it will be used, with your lamp on for four hours, while somebody is there. Read "inside" on the phone page. If it goes over 60 °C, use a smaller lamp or a more open place. The supply's maker lists it for air of at most 60 °C. The electronics need about 1 W by our estimate, and we have not measured how warm it gets in here.

## Setting it up

**On the table, with the mains unplugged.** You need a computer with the Arduino IDE and an old USB cable that you cut.

1. In the Arduino IDE install "esp32 by Espressif Systems" (3.3.5 works, and 2.0.9 too) and the library ArduinoJson 7.
2. Open [`firmware/wifi_switch`](firmware/wifi_switch/wifi_switch.ino). Choose the board "ESP32C3 Dev Module", *USB CDC On Boot* "Enabled", and *Partition Scheme* "Minimal SPIFFS (1.9MB APP with OTA)".
3. Connect the cable to the five holes at the board's edge: **5V** red, **D-** white, **D+** green, **G** black. For the first time join **B** to **G** while you plug the cable in, and load the program. Then take that bridge away and plug the cable in again.
4. Open the serial monitor at 115200. It shows the name and the password of the adapter's own Wi-Fi. The password is different for every unit, so write it down.
5. Join that Wi-Fi with your phone and open `http://192.168.4.1`. Enter your home's Wi-Fi (2.4 GHz), a name, and a password for the page. For sunset timers also enter your place.
6. **Take the cable off for good.** Later programs go in through the Settings page.

After that the phone page is at the address that the Settings page shows, such as `http://wifi-bulb-12ab.local`. Some phones can't open such names. Then look up the adapter's address in your router. The user name is `admin`. Save the page on your phone's home screen.

When your home's Wi-Fi is away for three minutes, for example after you changed the router, the adapter opens its own Wi-Fi again.

### From anywhere, with Boodskap

1. In your Boodskap Space, add a Thing and copy its address and its token.
2. Enter both on the Settings page. The address goes without `/messages` at the end.

It reports `switched_on`, `module_temperature` and `alarm` every five minutes and at every change. It obeys two commands, usually within about 10 seconds: `switch` with `true` or `false`, and `on_for_min` with 1 to 1440. Orders from before a restart or a gap in the internet are passed over, so that nothing comes on by surprise.

The token is stored on the board. This connection has not been tried with a real Space yet.

## When something does not work

| What you see | What to do |
|---|---|
| "It switched off: too hot" | Let it cool. Use a smaller lamp or a more open place |
| "It switched off: no temperature" | The heat sensor has failed. Don't use the adapter any more |
| Dead, also after a while | The fuse or the thermal cut-off may have opened. Don't replace them alone: find out why it got hot |
| The page does not open | Has the router given it a new address? Reserve one for it in the router. Can you see a Wi-Fi called `wifi-bulb-...`? Then it does not reach your home's Wi-Fi |
| Timers come at the wrong time | It needs the internet once after each power cut, to get the time |

## Tests

```
ARDUINOJSON=folder/of/ArduinoJson/src tests/run.sh
```

They need g++, Node.js and Playwright with Chromium, and run the very file that decides on the board: heat, countdown, timers, sunrise and sunset, summer time, kept settings, and every button of both pages in a real browser. They pass, and the program compiles for the ESP32-C3. The Wi-Fi, the reports to Boodskap and the updates have only been compiled. Nothing has run on a real board.

## Packaging

![The open box from above, with the Wi-Fi bulb holder in its thermocol pocket](docs/images/packaging_open.png)

A snug cardboard box, 200 x 100 x 100 mm inside, with pockets cut from flat thermocol (EPS) sheets. [`packaging`](packaging) has the cutting files, full-size paper patterns and a packing guide. It is a design: nothing has been cut or drop-tested yet.

## To make this a product

It is a starting point that a company can take further. **It must not be sold or installed for others as it is.**

- **Test first, in a proper laboratory:** heating with the largest lamp at 40 °C, insulation and creepage distances, a glowing wire on the case, the cap's grip in turning and pulling, thousands of switchings with LED lamps, and radio.
- **Mould it:** a case of V-0 polycarbonate, closed for good, with the contacts of the holder built in.
- **Electronics:** a relay that breaks both wires, so that "off" really disconnects the lamp. A fuse that breaks more current. A meter chip, if you want to show watts.
- **Lower cost in large numbers:** the bare ESP32-C3 chip instead of the module, and a supply built from single parts. Both need more design work and their own certification.
- **Program:** signed updates, secure boot and encrypted flash, and a password on a label for each unit.
- **Look into:** IEC 61184 for bayonet lampholders, IEC 60669-2-1 (IS/IEC 60669-2-1) for electronic switches, IEC 60664-1 for the distances on the board, BIS certification, WPC equipment type approval for the radio, and the rules for electronic waste. Ask BIS which of them apply to an adapter. Rules change, so ask for the current list.

## In this repository

| Folder | What is in it |
|---|---|
| [`firmware`](firmware) | The program for the ESP32-C3, and its two web pages |
| [`tests`](tests) | Tests that need no hardware |
| [`hardware`](hardware) | STL, 3MF and STEP files, and the source of the 3D model in `source` |
| [`hardware/pcb`](hardware/pcb) | The circuit board: KiCad project and all files for a board maker |
| [`with-shelly-module`](with-shelly-module) | The other way to build it, with a closed, bought module |
| [`docs`](docs) | Wiring diagram and pictures |
| [`packaging`](packaging) | Cardboard box and thermocol insert: cutting files, paper patterns and the packing guide |

## License

[MIT](LICENSE). The root certificate in the program comes from the Boodskap library (Apache 2.0), and the 3D models of standard parts from KiCad (CC BY-SA 4.0 with an exception for designs). The names of parts are trademarks of their owners. This project has no connection with them.
