# High-Speed Spool Joint Detector

This repository contains the hardware CAD files, Arduino firmware, and PC alert software for an automated color-based joint/splice detection system. It is designed to monitor a fast-moving spool of paper (e.g., in continuous-feed machinery or printing presses) and trigger an immediate alert when a foreign color (a joint or splice) passes the sensor.

## Why is this required? (The Problem Statement)

In digital printing applications (such as roll-form label printing), paper spools are rarely perfectly continuous. Often, multiple separate sheets or partial rolls are spliced together using tape to form a full spool. This taped joint slightly increases the thickness and rigidity of the material.

If this thicker, taped section passes under a high-precision printhead, it can cause severe mechanical damage or catastrophic head strikes. This detector serves as an early-warning system. When a joint is detected, the alarm triggers, giving the machine operator enough time to safely lift the printhead, let the spool roll until the taped section has passed, and resume printing without risking expensive equipment damage.

## Features

* **Fast Response:** Optimized TCS3200 color sensing logic capable of detecting rapid changes.
* **Auto-Calibration:** Calibrates to the baseline paper color for the first 5 seconds on startup.
* **Dual Operation Modes:** Can run completely standalone on battery power or connected to a PC for an on-screen operator UI.
* **Adaptable Mounting:** Designed with a customizable clamp system to fit various machine frames or rods.

---

## Repository Structure

* `/CAD` - Contains the SolidWorks assembly (`Case.SLDASM`) and the individual parts for 3D printing (`back`, `c1`, `c2`, `cover`, `front.sldasm`).
* `/Arduino script` - Contains the `.ino` file to be flashed to the Arduino Nano.
* `/Alert script` - Contains the Python monitoring application (`alert.py`), `requirements.txt`, and a compiled `/dist` folder containing the ready-to-run `.exe`.

---

## Bill of Materials (BOM)

### Electronics
* 1x Arduino Nano
* 1x TCS3200 Color Sensor
* 1x Active Buzzer / Alarm
* 1x 2-Cell Li-ion Battery Holder
* 2x Li-ion Cells (for Standalone Mode)
* 1x 5V Voltage Regulator Module (e.g., LM2596 Buck Converter)
* 1x USB Mini-B or Micro-B Cable (depending on your specific Nano model, for PC Mode/Programming)
* Jumper wires

### Hardware & Mounting
* 2x 10mm M5 Brass Threaded Inserts
* 2x 30mm M5 Hex Socket Head Screws
* 2x 8mm M4 Brass Threaded Inserts
* 2x 20mm M4 Hex Socket Head Screws

### 3D Printed Parts
Print the following files from the `/CAD` folder:
* `back`
* `c1`
* `c2`
* `cover`
* `front`

---

## Pin Connections & Wiring Diagram

### TCS3200 Color Sensor
| Sensor Pin | Arduino Nano Pin |
| :--- | :--- |
| S0 | D2 |
| S1 | D3 |
| S2 | D4 |
| S3 | D5 |
| OUT | D6 |
| VCC | 5V |
| GND | GND |

### Active Buzzer
| Buzzer Pin | Arduino Nano Pin |
| :--- | :--- |
| Signal / Positive | D12 |
| GND / Negative | GND |

### Power System (Standalone Mode)
| Component | Connection |
| :--- | :--- |
| **Battery Holder (Positive)** | 5V Regulator Module (IN +) |
| **Battery Holder (Negative)** | 5V Regulator Module (IN -) |
| **5V Regulator (OUT +)** | Arduino Nano **5V Pin** |
| **5V Regulator (OUT -)** | Arduino Nano **GND Pin** |

*(Note: When connecting the system to a PC via USB, remove the batteries or disconnect the 5V regulator to avoid powering the Nano from two sources simultaneously.)*

---

## Modes of Operation

### 1. Standalone Mode
Designed for completely wireless operation on the machine.
* **Setup:** Mount the assembled case onto a structural rod or bracket on your machinery.
* **Power:** Powered internally by the two Li-ion cells running through the 5V regulator.
* **Alert:** When a joint is detected, the built-in buzzer will ring continuously for 5 seconds to alert the floor operators before resetting.

### 2. PC Connection Mode
Designed for noisy environments where a buzzer might be suppressed by machinery noise, or for central operator control.
* **Setup:** Mount the assembly to the machine. Do not install the Li-ion batteries. 
* **Power:** Connect the Arduino Nano to the operator's PC via the USB cable.
* **Alert:** The physical buzzer will sound, and simultaneously, the `Joint_monitor.exe` running on the PC will force a massive red UI popup on the screen, ensuring the operator takes immediate action.

---

## Installation & Setup Instructions

### Hardware Assembly
1. **Prepare the Front Casing:** Heat-press the two 10mm M5 brass inserts into the designated holes on the 3D printed `front` part.
2. **Prepare the Mounting Clamp:** Heat-press the two 8mm M4 brass inserts into the `c1` part.
3. **Install Electronics:** Wire the components according to the pinout above and seat the Nano, Sensor, and Power components into the casing.
4. **Mounting:** Position the assembly onto your desired mounting rod or bracket. Use the two 20mm M4 screws to secure the clamp (`c1` and `c2`), and use the two 30mm M5 screws to secure the main casing assembly together.

### Arduino Firmware
1. Open the `.ino` file in the `/Arduino script` folder using the Arduino IDE.
2. Select **Arduino Nano** from the Boards menu (you may need to select "Old Bootloader" depending on your Nano).
3. Compile and upload the code. 
4. *Note: Ensure your code prints `CRITICAL_TRIGGER` over the Serial monitor when a joint is detected, as this is what the Python UI listens for.*

### PC Alert Software
You do not need to install Python if you are just using the application. 

**Using the Executable:**
1. Navigate to `/Alert script/dist/` and run the executable.
2. A small status window will appear in the top right of your screen. It will automatically find and connect to the Arduino.
3. **To run automatically on boot (Windows):** Press `Win + R`, type `shell:startup`, and press Enter. Copy the `.exe` (or a shortcut to it) into this folder. It will now launch every time the PC starts.

**Running from Source (For Developers):**
If you wish to modify the UI, you can run the raw Python script:
1. Navigate to `/Alert script`.
2. Install dependencies: `pip install -r requirements.txt` (Installs `pyserial`).
3. Run the script: `python alert.py`

---

## How to Calibrate
Whenever the system powers on (or when you click **"CALIBRATE SYSTEM"** on the PC UI), the Arduino begins a 5-second baseline calibration. 
1. Ensure the standard, clean paper is flowing under the sensor.
2. Wait 5 seconds.
3. The system is now locked onto that baseline color and is actively monitoring for deviations.