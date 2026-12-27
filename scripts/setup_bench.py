"""Optional settings for a dedicated, unconfigured Ethernet bench Pi."""
import json
from pathlib import Path

root = Path('/home/fpp/media/config')
configs = {
    'ci-universes.json': {'channelInputs': [dict(type='universes', enabled=1, timeout=300, universes=[])]},
    'co-universes.json': {'channelOutputs': [dict(type='universes', enabled=1, startChannel=1, channelCount=3, interface='eth0', universes=[])]},
    'channeloutputs.json': {'channelOutputs': [dict(type='GenericUDP', enabled=1, startChannel=1, channelCount=3, address='127.0.0.1', port=39187, tokens='{data}', monitor=0, deDuplicate=0, description='HornBench')]}
}
for name in configs:
    if (root / name).exists():
        raise SystemExit('Nothing changed. Review existing config: ' + name)
for name, settings in configs.items():
    with (root / name).open('x') as out:
        json.dump(settings, out, indent=2)
print('Bench channels 1-3 installed. Restart FPPD.')
