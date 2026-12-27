# Parts and wiring

## Controller bench

A rotating Christmas prop can use the controller without any of the horn frame parts below. Supplier links identify the parts and may lead to newer revisions. Check the model before ordering.

| Part | Manufacturer number | Supplier |
|---|---|---|
| Raspberry Pi 3 Model B+ | SC0073 | [DigiKey 2648-SC0073-ND](https://www.digikey.com/en/products/detail/raspberry-pi/RASPBERRY-PI-3-MODEL-B/1690-1025-ND/8571724) |
| Cytron brushed DC driver | MD10C, Rev 3.0 tested | [RobotShop RB-Cyt-132](https://www.robotshop.com/products/cytron-13a-5-30v-single-dc-motor-controller) · confirm revision |
| goBILDA Yellow Jacket, 12 V, 84 RPM no load, 71.2:1, 8 mm REX shaft | [5203-2402-0071](https://www.servocity.com/5203-series-yellow-jacket-planetary-gear-motor-71-2-1-ratio-24mm-length-8mm-rex-shaft-84-rpm-3-3-5v-encoder/) | ServoCity · [motor specifications](https://www.gobilda.com/content/spec_sheets/5203-2402-0071_spec_sheet.pdf) |

Also provide a microSD card with FPP, Ethernet, a suitable USB supply for the Pi, motor supply, wiring, overcurrent protection and a physical power cutoff sized for the load. The motor encoder is unused.

![Bench wiring by terminal label](wiring.svg)

Wire with power disconnected. Follow the printed terminal labels. Never connect motor supply voltage to the Pi. See [pin table and precautions](../README.md#bench-wiring) before applying power.

![Raspberry Pi 3 B+ header connections on the test bench](bench5.jpg)

Use the BCM and physical pin numbers above. The photo includes other leads, so wire by pin number rather than color.

## Rotating horn example

![Side view of the drive with the 84 RPM motor and two 8-hole channels](bench0.jpg)

| Top plate | Pulley end |
|---|---|
| ![Top plate and channel mounting](bench1.jpg) | ![End of the drive and belt between the channels](bench2.jpg) |

![Underside showing the motor and slip ring](bench3.jpg)

The assembled drive uses **two 8-hole, 216 mm low-side U-channels**. Use the hole count when ordering. The belt runs between the channels around two equal pulleys.

[Download DriveLayout.blend](https://raw.githubusercontent.com/JerryJewell/Chad-s-FPP-Motor-Controller/main/docs/DriveLayout.blend) · Blender 5.3 · metric units

This simplified mechanical layout shows the motor, shaft, timing belt, pulleys and support hardware. Each object and mesh name begins with its supplier SKU or Amazon ASIN. Repeated parts are labeled by position. The Cionyce turntable is centered on the drive shaft. Its 304.8 mm nominal outside diameter follows the 12-inch listing. The 250 mm opening and 8 mm height are model assumptions. Measure the actual bearing and hole pattern before fabrication. The cabinet, horn, electronic boards and wiring are excluded. The colored shapes show approximate envelopes only. Use supplier STEP data for fit checks and machining. **Slip ring clearance:** The Blender placeholder is 44 mm across and 36 mm tall. The CNBTR listing specifies a 54 mm outside diameter. Allow for the extra 5 mm on each side and measure the actual body, flange, holes and shaft before fabricating a mount. The modeled belt has 63 teeth, a 5 mm HTD pitch, 9 mm width and 315 mm nominal pitch length. The pulley centers in the drawing are approximately 97.47 mm apart. Tooth shape is illustrative. Check tracking and tension on the physical drive.

The counts below describe the layout, not a complete shopping list. The motor is listed above. The two 24-tooth pulleys give a 1:1 ratio. Follow each ServoCity link for drawings and available CAD downloads.

| Part | ServoCity number | Layout count |
|---|---|---:|
| Low-side U-channel, **8 holes**, 216 mm | [1121-0008-0216](https://www.servocity.com/1121-series-low-side-u-channel-8-hole-216mm-length/) | 2 |
| Cionyce 12-inch aluminum turntable bearing | [Amazon B0CCNZST9K](https://www.amazon.com/dp/B0CCNZST9K?th=1) | 1 |
| CNBTR two-wire slip ring, 2 circuits | [Amazon B0GTYYKLJZ](https://www.amazon.com/dp/B0GTYYKLJZ?th=1) | 1 |
| Pattern plate, 3 × 3 holes, 96 × 96 mm | [1123-0096-0096](https://www.servocity.com/1123-series-pattern-plate-3-x-3-hole-96-x-96mm/) | 1 |
| Quad block mount, 27-1 | [1201-0027-0001](https://www.servocity.com/1201-series-quad-block-pattern-mount-27-1/) | 2 |
| Clamping hub, 12 mm bore | [1301-0016-0012](https://www.servocity.com/1301-series-clamping-hub-12mm-bore/) | 3 |
| Flange bearing block, 12 mm bore | [1622-0032-0012](https://www.servocity.com/12mm-bore-heavy-duty-flange-mount-bearing-pillow-block/) | 2 |
| Clamping collar, 12 mm bore | [2910-0926-0012](https://www.servocity.com/2910-series-aluminum-clamping-collar-12mm-id-x-26mm-od-9mm-length/) | 1 |
| HTD timing belt, 315 mm × 9 mm, 63T | [3412-0009-0315](https://www.servocity.com/3412-series-5mm-htd-pitch-timing-belt-9mm-width-315mm-pitch-length-63-tooth/) | 1 |
| Hub-mount pulley, 24T, 14 mm bore | [3411-0014-0024](https://www.servocity.com/3411-series-5mm-htd-pitch-aluminum-hub-mount-timing-belt-pulley-14mm-bore-24-tooth/) | 1 |
| Motor pulley, 24T, 8 mm REX bore | [3417-4008-0024](https://www.servocity.com/3417-series-5mm-htd-pitch-set-screw-pinion-timing-belt-pulley-8mm-rex-bore-24-tooth/) | 1 |
| Aluminum tube, 12 mm OD × 100 mm | [4100-1012-0100](https://www.servocity.com/4100-series-aluminum-tube-10mm-id-x-12mm-od-100mm-length/) | 1 |

The linked CNBTR model is the two-wire version used on this horn. The seller lists the selected variant as 240 V, 10 A per circuit, 2 circuits, 22 mm bore and 54 mm OD. These are listing details, not independently tested ratings. The photo shows center leads, so verify the opening before assuming that a shaft can pass through it. Other models are available. Match the circuit count, electrical ratings, rotational speed and mounting dimensions to your prop. The motor controller itself does not require a slip ring.

### Optional build — a rotating Pi for LED effects

A two-circuit slip ring can carry low-voltage DC power to a rotating prop. Put a second Raspberry Pi running FPP and a compatible pixel output board on the rotating side. The Pi generates LED data locally, so no data wire crosses the rotating joint. Keep the motor controller and its Pi stationary. This concept has not been bench-tested here.

- **Stationary side.** Feed a fused DC supply into one circuit for positive and one for return. These two wires are dedicated to power. If the horn uses them for speaker audio, use additional circuits or a separate power path.
- **Rotating side.** For a 12 V feed, use a suitable regulated 5 V converter for the Pi. Give the pixels a separate fused branch at their rated voltage. Never feed 12 V to the Pi or run the pixel load through its header. Check the combined peak current, converter losses and voltage drop under load. Both contacts carry the full loop current.
- **Playback.** Store the sequence on the rotating Pi for local playback. For live xLights output, configure a separate network target for the rotating Pi over Wi-Fi and test coverage through a complete revolution. Use the correct data level and signal ground for the pixel interface. Secure and balance all rotating hardware.

See [Pi 3 B+ specifications](https://www.raspberrypi.com/products/raspberry-pi-3-model-b-plus/) and [Adafruit’s Raspberry Pi pixel wiring guide](https://learn.adafruit.com/neopixels-on-raspberry-pi/raspberry-pi-wiring).

### Fastener reference

These M4 × 0.7 mm fasteners came in packs of 25. The pack size does not indicate how many the assembly needs.

- 5 mm socket head screw · [2800-0004-0005](https://www.servocity.com/m4-x-0-7mm-zinc-plated-socket-head-screw-5mm-length-25-pack/)
- 11 mm socket head screw · [2800-0004-0011](https://www.servocity.com/m4-socket-head-screws/)
- 12 mm socket head screw · [2800-0004-0012](https://www.servocity.com/m4-x-0-7mm-zinc-plated-socket-head-screw-12mm-length/)
- Nylock nut · [2812-0004-0007](https://www.servocity.com/m4-x-0-7mm-nylock-nut/)

[Back to installation and sequencing](../README.md#installation)
