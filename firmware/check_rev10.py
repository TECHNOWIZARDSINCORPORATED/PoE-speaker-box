"""Validate the rev 10 ESPHome profile, ADC scaling and KiCad XML netlist without device keys."""
import argparse
from itertools import product
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import yaml

HERE = Path(__file__).resolve().parent


def check_adc(config, values):
    """Static 0–70 °C divider model. Hardware startup waveforms still need measurement."""
    sensors = {s["id"]: s for s in config["sensor"] if "id" in s}
    ntc = next(s for s in config["sensor"] if s["platform"] == "ntc")
    resistance = sensors["ntc_resistance"]
    if (values["R20"], values["R21"], values["R22"], values["TH1"]) != (
        "56k 1%", "4.7k 1%", "56k 1%", "10k NTC B3380"
    ):
        raise ValueError("Unexpected rev 10 divider values")
    scale = float(config["substitutions"]["v12_scale"])
    if not math.isclose(scale, 1 + 56 / 4.7) or sensors["v12_samples"]["filters"] != [
        {"multiply": "${v12_scale}"}
    ]:
        raise ValueError("Check V12 divider scaling")
    if any(sensors[k]["attenuation"] != "6db" for k in ("v12_samples", "ntc_voltage")):
        raise ValueError("Check ADC range")
    if (resistance["sensor"] != "ntc_voltage" or resistance["configuration"] != "DOWNSTREAM"
            or resistance["resistor"] != "56kOhm" or resistance["reference_voltage"] != "${v3v3_measured}"
            or ntc["sensor"] != "ntc_resistance" or ntc["calibration"] != {
                "b_constant": "3380", "reference_temperature": "25°C", "reference_resistance": "10kOhm"
            }):
        raise ValueError("Check R22 pull-up, TH1 and NTC calibration")
    vdd = float(config["substitutions"]["v3v3_measured"].removesuffix("V"))
    if not 3.15 <= vdd <= 3.45:
        raise ValueError("TP2 calibration outside the CH390H operating range")

    # Check 1% component corners at both supply limits. Values are in kΩ.
    tol = (0.99, 1.01)
    v12 = [supply / (1 + 56 * top / (4.7 * bottom))
           for supply, top, bottom in product((11.6, 12.4), tol, tol)]
    ntc_voltages = []
    for supply, temp, r25, beta, pullup in product((3.0, 3.6), range(71), tol, tol, tol):
        ntc_r = 10 * r25 * math.exp(3380 * beta * (1 / (273.15 + temp) - 1 / 298.15))
        ntc_voltages.append(supply * ntc_r / (56 * pullup + ntc_r))
    if max(v12 + ntc_voltages) > 1.4 or min(ntc_voltages) <= 0.02:
        raise ValueError("Divider voltage outside the intended startup or measurement range")
    print(f"Rev 10: GPIO1 {min(v12):.3f}–{max(v12):.3f} V, "
          f"GPIO7 {min(ntc_voltages):.3f}–{max(ntc_voltages):.3f} V (static model)")


def check_supply(values):
    """TPS563201 static corners, excluding load regulation, ripple and PCB losses."""
    if (values["R16"], values["R17"]) != ("33k 1%", "10k"):
        raise ValueError("Check the rev 10 buck feedback divider")
    voltages = [vref * (1 + 33 * top / (10 * bottom))
                for vref, top, bottom in product((0.749, 0.787), (0.99, 1.01), (0.99, 1.01))]
    if min(voltages) < 3.15 or max(voltages) > 3.45:
        raise ValueError("Buck divider exceeds CH390H limits")
    print(f"Rev 10: V3V3 {min(voltages):.4f}–{max(voltages):.4f} V (static model)")


def check_audio(config, amp):
    """The driver interpolates linearly in dB, then rounds to 0.5 dB steps."""
    analog = float(amp["analog_gain"].removesuffix("dB"))
    lower = float(amp["volume_min_db"].removesuffix("dB"))
    upper = float(config["substitutions"]["amp_max_db"].removesuffix("dB"))
    if (amp["volume_max_db"] != "${amp_max_db}" or analog != -6.5
            or (analog + lower, analog + upper) != (-60, -18)):
        raise ValueError("Check TAS5805M gain and total volume range")
    if not any(s.get("platform") == "tas58xx" and s.get("tas58xx_id") == amp["id"]
               and s.get("activate") for s in config.get("switch", [])):
        raise ValueError("Missing manual TAS5805M activation switch")
    if not any(b.get("platform") == "restart" for b in config.get("button", [])):
        raise ValueError("Missing ESP32 restart button")


def check_startup(config, reset):
    """Normal ESPHome boot. Recovery mode and actual pulse timing need bench tests."""
    psram = config["psram"]
    if psram["mode"] != "octal" or psram.get("enable_ecc") != "true":
        raise ValueError("Enable ECC on the module's octal PSRAM")
    eth = config["ethernet"]
    if "reset_pin" in eth or reset["platform"] != "gpio" or reset["pin"].get("inverted") != "true":
        raise ValueError("CH390H reset must have one active-low GPIO output and no driver reset pin")
    pulses = [(float(trigger["priority"]), action["lambda"])
              for trigger in config["esphome"]["on_boot"] for action in trigger["then"]
              if "eth_reset" in action.get("lambda", "")]
    if len(pulses) != 1:
        raise ValueError("Expected one CH390H boot reset")
    priority, pulse = pulses[0]
    # Defaults from ESPHome 2026.11.2 setup_priority::ETHERNET and ::HARDWARE.
    if not float(eth.get("setup_priority", 250)) < priority < float(reset.get("setup_priority", 800)):
        raise ValueError("Run the CH390H pulse after GPIO setup and before Ethernet")
    if "".join(pulse.split()) != (
        "id(eth_reset).turn_on();esphome::delayMicroseconds(2000);"
        "id(eth_reset).turn_off();esphome::delayMicroseconds(10000);"
    ):
        raise ValueError("Check CH390H reset pulse and synchronous startup wait")


def check(config, netlist):
    nets = {}
    gpio = {}
    for net in netlist.findall("./nets/net"):
        name = net.get("name").removeprefix("/")
        for node in net.findall("node"):
            nets[node.get("ref"), node.get("pin")] = name
            pin = re.fullmatch(r"IO(\d+)_\d+", node.get("pinfunction", ""))
            if node.get("ref") == "U1" and pin and not name.startswith("unconnected"):
                gpio[name] = "GPIO" + pin[1]

    def require(ok, message):
        if not ok:
            raise ValueError(message)

    def item(section, key, value):
        return next(x for x in config[section] if x.get(key) == value)

    require(netlist.findtext("./design/sheet/title_block/rev") == "802.3af rev 10",
            "Use the rev 10 KiCad netlist")
    eth = config["ethernet"]
    reset = item("output", "id", "eth_reset")
    check_startup(config, reset)
    i2s = config["i2s_audio"][0]
    amp = item("audio_dac", "id", "amp")
    dip = item("binary_sensor", "id", "mono_dip")["pin"]
    boot = item("binary_sensor", "name", "BOOT")["pin"]
    actual = {
        "SPI_CLK": eth["clk_pin"], "SPI_MISO": eth["miso_pin"], "SPI_MOSI": eth["mosi_pin"],
        "ETH_CS_N": eth["cs_pin"], "ETH_INT": eth["interrupt_pin"], "ETH_RST_N": reset["pin"]["number"],
        "I2C_SDA": config["i2c"]["sda"], "I2C_SCL": config["i2c"]["scl"],
        "AMP_PDN": amp["enable_pin"], "I2S_BCLK": i2s["i2s_bclk_pin"],
        "I2S_LRCLK": i2s["i2s_lrclk_pin"], "I2S_DATA": item("speaker", "id", "audio_out")["i2s_dout_pin"],
        "MODE_N": dip["number"], "BOOT_N": boot["number"],
        "STATUS_LED": item("light", "id", "indicator")["pin"],
        "V12_SENSE": item("sensor", "id", "v12_samples")["pin"],
        "TEMP_SENSE": item("sensor", "id", "ntc_voltage")["pin"],
    }
    for net, pin in actual.items():
        require(gpio.get(net) == pin, f"{net}: firmware {pin}, KiCad {gpio.get(net)}")
    require(len(set(actual.values())) == len(actual), "Duplicate GPIO")
    require(eth["type"] == "CH390" and "wifi" not in config, "Expected wired CH390")
    require(amp["dac_mode"] == "BTL" and amp["model"] == "TAS5805M", "Unexpected amplifier mode")
    check_audio(config, amp)
    require(dip["inverted"] == boot["inverted"] == "true", "SW1/SW2 must be active low")
    for ref, pins in {
        "R14": ("V3V3", "ADR_FAULT"), "R20": ("V12", "V12_SENSE"),
        "R21": ("V12_SENSE", "GND_SEC"), "R22": ("V3V3", "TEMP_SENSE"),
        "C52": ("V12_SENSE", "GND_SEC"), "C53": ("TEMP_SENSE", "GND_SEC"),
        "C30": ("ESP_EN", "GND_SEC"), "R24": ("V12", "GND_SEC"),
        "C46": ("V3V3", "GND_SEC"),
        "R16": ("BUCK_OUT", "BUCK_FB"), "R17": ("BUCK_FB", "GND_SEC"),
        "C5": ("BST_AP", "AMP_LP"), "C6": ("BST_AN", "AMP_LN"),
        "C7": ("BST_BP", "AMP_RP"), "C8": ("BST_BN", "AMP_RN"),
        "TH1": ("TEMP_SENSE", "GND_SEC"), "D3": ("GND_SEC", "LED_A"),
        "SW1": ("MODE_N", "GND_SEC"), "SW2": ("BOOT_N", "GND_SEC"),
    }.items():
        require((nets[ref, "1"], nets[ref, "2"]) == pins, f"Unexpected connection on {ref}")
    values = {c.get("ref"): c.findtext("value") for c in netlist.findall("./components/comp")}
    require(values["R14"].startswith("15k ") and int(amp["address"], 0) == 0x2D, "Check ADR resistor")
    require(values["U2"] == "CH390H" and values["U1"].endswith("N8R8"), "Check fitted devices")
    require(all(values[c].startswith("100n ") for c in ("C52", "C53")), "Check ADC filter capacitors")
    require(all(values[c] == "220n / 50V X7R" for c in ("C5", "C6", "C7", "C8")),
            "Check TAS5805M bootstrap capacitors")
    require(all(values[c] == "1u / 50V X5R" for c in ("C30", "C33", "C34", "C35", "C43", "C46", "C47")),
            "Check 1 µF capacitor ratings")
    load = netlist.find("./components/comp[@ref='R24']")
    require(load is not None and load.findtext("value") == "270R 1% 1W"
            and all(load.find(f"property[@name='{attr}']") is not None
                    for attr in ("dnp", "exclude_from_bom")), "Check R24 load option")
    check_supply(values)
    check_adc(config, values)
    return len(actual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlist", type=Path, nargs="?", default=HERE.parent / "hardware/kicad/controle.xml")
    args = parser.parse_args()
    profile = yaml.load((HERE / "poe-speaker-rev10.yaml").read_text(), Loader=yaml.BaseLoader)
    xml = ET.parse(args.netlist)
    print(f"Rev 10: {check(profile, xml)} GPIOs and circuit checks OK")
