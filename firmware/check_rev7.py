"""Cross-check the ESPHome profile against KiCad's exported netlist. No secrets required."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import yaml

HERE = Path(__file__).resolve().parent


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

    eth = config["ethernet"]
    i2s = config["i2s_audio"][0]
    amp = item("audio_dac", "id", "amp")
    dip = item("binary_sensor", "id", "mono_dip")["pin"]
    boot = item("binary_sensor", "name", "BOOT")["pin"]
    actual = {
        "SPI_CLK": eth["clk_pin"], "SPI_MISO": eth["miso_pin"], "SPI_MOSI": eth["mosi_pin"],
        "ETH_CS_N": eth["cs_pin"], "ETH_INT": eth["interrupt_pin"], "ETH_RST_N": eth["reset_pin"],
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
    require(dip["inverted"] == boot["inverted"] == "true", "SW1/SW2 must be active low")
    for ref, pins in {
        "R14": ("V3V3", "ADR_FAULT"), "R20": ("V12", "V12_SENSE"),
        "R21": ("V12_SENSE", "GND_SEC"), "R22": ("V3V3", "TEMP_SENSE"),
        "TH1": ("TEMP_SENSE", "GND_SEC"), "D3": ("GND_SEC", "LED_A"),
        "SW1": ("MODE_N", "GND_SEC"), "SW2": ("BOOT_N", "GND_SEC"),
    }.items():
        require((nets[ref, "1"], nets[ref, "2"]) == pins, f"Unexpected connection on {ref}")
    values = {c.get("ref"): c.findtext("value") for c in netlist.findall("./components/comp")}
    require(values["R14"].startswith("15k ") and int(amp["address"], 0) == 0x2D, "Check ADR resistor")
    require(values["U2"] == "CH390H" and values["U1"].endswith("N8R8"), "Check fitted devices")
    require(values["R20"] == "56k 1%" and values["R21"] == "10k", "Check voltage divider")
    require(float(config["substitutions"]["v12_scale"]) == 1 + 56 / 10, "Check nominal V12 scale")
    require(item("sensor", "id", "ntc_resistance")["configuration"] == "DOWNSTREAM", "NTC polarity")
    require(values["R22"] == "10k" and values["TH1"] == "10k NTC B3380", "Check NTC circuit")
    return len(actual)


if __name__ == "__main__":
    profile = yaml.load((HERE / "poe-speaker-rev7.yaml").read_text(), Loader=yaml.BaseLoader)
    xml = ET.parse(HERE.parent / "hardware/kicad/controle-rev7.xml")
    print(f"Rev 7: {check(profile, xml)} GPIOs and circuit checks OK")
