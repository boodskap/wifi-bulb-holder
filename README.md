# Wi-Fi Bulb Holder

A slim adapter that makes any lamp a Wi-Fi lamp. It plugs into your bulb holder, and your lamp plugs into it. Switch it from a phone, set timers for each day of the week or for sunset, start a countdown, and see how much power the lamp takes. It also works with [Boodskap](https://boodskap.io), an IoT platform, from anywhere.

| The adapter | In use |
|---|---|
| ![The slim white adapter with a B22 bulb cap on top and one blue ring](docs/images/closed.png) | ![The adapter hanging in a bulb holder with an LED lamp in it](docs/images/in_use.png) |

50 mm across, 116 mm long without the bulb cap, about 175 g. For B22 bayonet holders, 230 V, **at most 2 A**.

> [!NOTE]
> This is an open-source prototype, shared for you to build, learn from and improve. The programs are tested on a computer, and trying them on real boards is the next step. Please review the design for your own needs and use it at your own discretion. If you build one, we'd love to hear how it goes.
>
> This product works with mains power or safety. Have a qualified person check it before use, and don't rely on it as your only protection.

> [!CAUTION]
> **There are 230 V inside this printed case.** Our other products keep mains out of printed parts. An adapter this small can't, so a bought, closed relay module does the switching, a second insulating sleeve goes around it, and the print is flame-retardant. That lowers the risk but does not make it a certified product. Nothing has been printed, wired, heated or tested for electrical safety yet.
>
> - **A qualified person does the wiring, checks it, and does the first test.**
> - **"Off" does not mean safe to touch.** Switch the wall switch off before you change the lamp. [Why](#why-off-is-not-safe)
> - **Never put a bare relay board or a home-made mains board into this case.** That would risk shock and fire.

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
- **Timers** for each day of the week, at a time or at sunrise or sunset. They run in the module, so your phone can be off.
- **Countdown,** such as "on now, off after 45 minutes", and an optional limit that always switches off after so many minutes.
- **Remote control** from the phone page at home, and through [Boodskap](#from-anywhere-with-boodskap) or Shelly's own app from anywhere.
- **Your wall switch still works.** When the power comes back the lamp comes on, as you expect of a lamp.
- **Protection:** it switches off at more than 2 A, and when the module gets too hot inside.

![The phone page: a large On button, a countdown and a list of timers](docs/images/phone_page.png)

## How it fits together

![Cutaway of the adapter in a bulb holder, with an LED lamp in it](docs/images/cutaway.png)

![Exploded view of the adapter with every part named](docs/images/exploded.png)

The pictures are drawn from the 3D model. Small details on the bought parts are simplified, and the wires are not drawn.

### What happens when something fails

| What happens | What the design does |
|---|---|
| Too much current | The module's own limit switches off at 2 A. The program looks a second time every 3 seconds |
| It gets too hot | The program switches off when the module reads 85 °C, and only allows "on" again when it is 15 °C cooler |
| The module fails and keeps heating | The one-shot thermal cut-off opens the circuit for good. The adapter is then waste |
| The Wi-Fi or the internet fails | Timers and limits go on in the module |
| The program stops | The module keeps its current limit, its own heat protection and the timers |
| **The relay sticks** | **It can't switch off.** Use the wall switch |
| **A short circuit** | **Only your house's breaker protects you.** It has to be 10 A or less |

### Why "off" is not safe

A bayonet lamp goes in either way round, and so does this adapter. In one of the two positions the module switches the neutral wire and not the live one. The lamp is off, but its contacts are still live.

## Parts and cost

About **₹4,400**. Prices were on Indian pages in 2026, and those marked "est." are our estimates.

| Part | About ₹ |
|---|---|
| **Shelly 1PM Mini Gen3** relay module, 29 × 34 × 16 mm. It has to be the **1PM**: the plain "1 Mini" does not measure current and can't keep the limit | 3,700 (a pair was ₹7,406) |
| B22 pendant bulb holder, plastic, 2 A 250 V, ISI mark, about 38 mm across, with a shade ring | 40 |
| B22 bulb cap, the metal end of an LED lamp, 22 × 25 mm. Sold to lamp makers, in packs | 5 |
| Thermal cut-off, one-shot, 94 °C or a little higher, 250 V, 2 A or more, with two crimp sleeves | 40 (est.) |
| PVC electrical conduit, 40 mm outside, about 35 mm inside, a piece of 42 mm | 50 (est.) |
| Wire: 0.75 mm², PTFE insulated, 300 V or more, 1 m. Glass or silicone sleeve. Ferrules, one of them a twin for 2 × 0.75 mm² | 150 (est.) |
| 3 **nylon** screws M2.5 × 4 mm, countersunk (ISO 7046) | 20 (est.) |
| About 100 g of flame-retardant polycarbonate (PC-FR, UL 94 V-0), and 2 g of blue TPU | 400 (est.) |

- **Module:** we read its size and ratings on shop pages, because its maker's site could not be reached from our tools. Check its data sheet. We did not find a BIS number for it.
- **Nylon screws,** so that no metal goes from the inside of the case to its outside. They must not be longer than 4 mm.
- There is no circuit board of our own in this product, because mains voltage doesn't belong on our boards.

## Printing

> [!TIP]
> Measure the holder, the bulb cap, the conduit and the module before you print. If yours differ, change `holder_d`, `skirt_d` and `shade_ring_d` in [`cup.part.txt`](hardware/source/cup.part.txt), `cap_bore` and `tube_d` in [`body.part.txt`](hardware/source/body.part.txt), and the module's size in [`cradle.part.txt`](hardware/source/cradle.part.txt).

| File in [`hardware/stl`](hardware/stl) | Material | Walls | Infill | Supports |
|---|---|---|---|---|
| `body.stl` | PC-FR, warm white | 8 | 100 % | no. Open end down |
| `cup.stl` | PC-FR, warm white | 5 | 60 % | only in the recess for the shade ring |
| `cradle.stl` | PC-FR | 3 | 20 % | no. Upside down, feet up |
| `ring.stl` | TPU, blue | 3 | 100 % | no |

[`plate_1_pc.3mf`](hardware/plate_1_pc.3mf) and [`plate_2_tpu.3mf`](hardware/plate_2_tpu.3mf) hold the parts lying the right way, and [`wifi_bulb_holder.step`](hardware/wifi_bulb_holder.step) is for a CAD program. Print slowly in 0.2 mm layers, in a warm, closed printer.

**Do not use PLA or PETG.** They get soft in the heat of a lamp. ABS holds the heat, but ordinary ABS burns easily, so take a flame-retardant kind.

### Will it hold?

We simulated the parts in polycarbonate at 60 °C, with a target of 3. The number says how many times the load a part would carry before it gives way.

| Load | Times |
|---|---|
| A knock of 30 N (3 kg) from the side at the lower end | 3.0 |
| A pull of 60 N (6 kg) on the lamp | 13.8 (cup), 29.9 (body) |
| 0.5 kg hanging on it for ten years | 108 |

These are estimates and not tests of a printed part. The neck is the weakest place. The crimped cap, the screws, falls and your old bulb holder were not simulated. Use lamps of less than 200 g.

## Wiring

![Wiring diagram: bulb cap, thermal cut-off, module and bulb holder](docs/images/wiring.png)

Also as a [PDF to print](docs/wiring_diagram.pdf).

| From | To |
|---|---|
| Bulb cap, contact 1 | Thermal cut-off, and from there to **L** of the module |
| Bulb cap, contact 2, and bulb holder, contact 2 | Together in the twin ferrule, to **N** |
| **O** of the module | Bulb holder, contact 1 |
| **SW** and the second L | Stay empty |

Go by the letters on the module. Strip 6 to 7 mm, and tighten the terminals with 0.4 Nm. **Crimp the thermal cut-off and never solder it,** because the heat would open it. Lay it against the module, in its own sleeve.

## Putting it together

For a qualified person, on a table, with nothing plugged in anywhere.

1. Saw the conduit to 42 mm and smooth its ends. Try all parts together without wires.
2. Clamp the bulb holder in the cup: skirt through the hole from above, shade ring from below.
3. Pull two wires, about 200 mm long and in a glass sleeve, through the neck of the body. Lead them through the two contacts of the bulb cap, solder them there, and cut them off. Pull the wires straight, so that they can't touch each other or the metal shell inside.
4. Push the cap onto the neck up to its foot. Press at least six dents into it with a blunt punch, right over the groove, 9 mm above the foot. Pull with 6 kg: it may not move or turn.
5. Put the module into the cradle, terminals toward the feet. Crimp the thermal cut-off into the wire from contact 1.
6. Lead both wires down through the cradle's channel and connect the terminals as in the table. Pull at every wire.
7. Slide the conduit over the cradle from the feet's side, with the wires to the holder through it. Connect the holder and close its cover.
8. Fold the wires away and push everything into the body. No wire may lie between the cup and the body. The cradle stands on the holder.
9. Cut threads into the three holes with a steel M2.5 screw. Then fit the nylon screws, until their heads are below the surface.
10. Stretch the blue ring into its groove. It covers the screws.

### Tests before the first use

For the same person, before anyone else may use it:

1. **With a meter:** contacts 1 and 2 of the cap are not joined, and neither has a connection to the cap's shell.
2. **Insulation:** wrap the case in foil, up to the cap. At 500 V DC between the foil and both contacts together, at least 7 MΩ. The same between the cap's shell and both contacts.
3. **First power** behind a 30 mA earth-leakage switch (RCCB) and a breaker of 10 A or less, in a test holder on the table, with one LED lamp.
4. **Heat:** let it hang the way it will be used, with your lamp on for four hours, while somebody is there. Read "inside" on the phone page. If it goes over 75 °C, use a smaller lamp or a more open place. The module is made for air of at most 40 °C, and we have not measured how warm it gets in here. The PVC sleeve gets soft at about 75 °C. It carries no weight, but it should stay well below that.

## Setting it up

You need a computer with Python 3.8 or later in the same Wi-Fi.

1. Plug the adapter in and switch on. Join the module's own Wi-Fi (its name starts with "Shelly") with your phone, open `http://192.168.33.1`, and enter your home's Wi-Fi, 2.4 GHz. Look up its new address there.
2. On its own page, install the newest firmware.
3. Download this repository and run:

   ```
   python3 tools/setup.py 192.168.1.50 --product bulb --name "Porch lamp" --lat 13.08 --lon 80.27
   ```

   Put in the address of your module, and your place for the sunset timers. It sets the limits, reads them back, loads the program, switches the module's open Wi-Fi off and asks you for a password. **If it says that the unit is not ready, don't use it.**
4. Open the address that it prints and save it on your phone's home screen. The user name is `admin`.

Run it again at any time to change something. Your timers stay.

| Option | Meaning |
|---|---|
| `--start on` or `off` | What the lamp does when the power comes back. First value: on |
| `--heat 85` | Switches off when the module is this hot inside, 60 to 90 °C |
| `--auto-off-min 120` | Always switches off after so many minutes. 0 is never |
| `--tz Asia/Kolkata` | Time zone, for the timers |
| `--boodskap URL` | See below |
| `--password-now` | The module already has a password |

**Leave the current limit alone** on the module's own page or app. The program does not notice if someone raises it there.

### From anywhere, with Boodskap

1. In your Boodskap Space, add a Thing and copy its address and its token.
2. Run `setup.py` again with `--boodskap` and the address, without `/messages` at the end. It asks for the token.

It reports `switched_on`, `power`, `current`, `voltage`, `energy`, `module_temperature` and `alarm` every five minutes and at every change. It obeys two commands, usually within about 10 seconds: `switch` with `true` or `false`, and `on_for_min` with 1 to 1440. Orders from before a restart or a gap in the internet are passed over, so that nothing comes on by surprise.

The token is stored in the program on the module. This connection is tested with an imitation of Boodskap only.

## When something does not work

| What you see | What to do |
|---|---|
| "It switched off: too hot" | Let it cool. Use a smaller lamp or a more open place |
| "It switched off: too much current" | Take the lamp out, with the wall switch off. It is broken or too large |
| "It switched off: no temperature" | The module's thermometer has failed. Don't use the adapter any more |
| Dead, also after a while | The thermal cut-off may have opened. Don't replace it alone: find out why it got hot |
| The page does not open | Has the router given it a new address? Reserve one for it in the router |
| Timers come at the wrong time | The module needs internet once after each power cut, to get the time |

## Tests

```
node tests/test_all.js
node tests/test_page.js      # needs Playwright with Chromium
```

They run the real program and `setup.py` against [an imitation of the module](tests/fake_module.js): limits, heat, current, orders, timers and the phone page. They pass. A real module may behave differently.

## Packaging

![The open box from above, with the Wi-Fi bulb holder in its thermocol pocket](docs/images/packaging_open.png)

A snug cardboard box, 195 x 100 x 100 mm inside, with pockets cut from flat thermocol (EPS) sheets. [`packaging`](packaging) has the cutting files, full-size paper patterns and a packing guide. It is a design: nothing has been cut or drop-tested yet.

## To make this a product

It is a starting point that a company can take further. **It must not be sold or installed for others as it is.**

- **Test first, in a proper laboratory:** heating with the largest lamp at 40 °C, insulation and creepage distances, a glowing wire on the case, the cap's grip in turning and pulling, thousands of switchings with LED lamps, and radio.
- **Mould it:** a case of V-0 polycarbonate, closed for good, with the contacts of the holder built in.
- **Own electronics:** a certified radio module with its own supply, relay and metering on one board, a fuse, and a relay that breaks both wires. Then "off" really disconnects the lamp.
- **A cheaper module:** the bought one is most of the price.
- **Look into:** IEC 61184 for bayonet lampholders, IEC 60669-2-1 (IS/IEC 60669-2-1) for electronic switches, BIS certification, WPC equipment type approval for the radio, and the rules for electronic waste. Ask BIS which of them apply to an adapter. Rules change, so ask for the current list.

## In this repository

| Folder | What is in it |
|---|---|
| [`firmware`](firmware) | The program for the module, and the phone page |
| [`tools`](tools) | `setup.py` puts them on the module and sets the limits |
| [`tests`](tests) | Tests that need no hardware |
| [`hardware`](hardware) | STL, 3MF and STEP files, and the source of the 3D model in `source` |
| [`docs`](docs) | Wiring diagram and pictures |
| [`packaging`](packaging) | Cardboard box and thermocol insert: cutting files, paper patterns and the packing guide |

## License

[MIT](LICENSE). Shelly is a trademark of its owner. This project has no connection with them.
