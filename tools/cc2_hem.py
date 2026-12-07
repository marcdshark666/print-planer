"""Hemkor axlar pa CC2 via MQTT 1026 XYZHomeControl {homed_axes: 'xyz'} (ur ElegooSlicers lan_service_web).
Anvandning: python cc2_hem.py [xyz|x|y|z]. Bara i vila. Skapad av All Knower 2026-12-07."""
import json, sys, time, os, urllib.request, paho.mqtt.client as mqtt
HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(HERE, '..', 'server', '.printer.json'), encoding='utf-8-sig'))
ax = (sys.argv[1] if len(sys.argv) > 1 else 'xyz').lower()
st = json.load(urllib.request.urlopen('http://127.0.0.1:5196/api/status', timeout=8))
assert not st.get('printing'), 'skrivaren skriver ut'
SN = cfg['sn']; CID = 'hund9_cc2'; ok = [False]
c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, CID); c.username_pw_set(cfg['user'], cfg['password'])
def om(c, u, m):
    s = m.payload.decode()
    if '"method":1026' in s: print('<-', s[:200]); ok[0] = '"error_code":0' in s
def oc(c, u, f, rc):
    c.subscribe(f'elegoo/{SN}/+/api_response'); c.subscribe(f'elegoo/{SN}/{CID}_req/register_response')
    c.publish(f'elegoo/{SN}/api_register', json.dumps({'client_id': CID, 'request_id': CID + '_req'}))
c.on_connect = oc; c.on_message = om; c.connect(cfg['ip'], 1883); c.loop_start()
for i in range(8):
    time.sleep(4)
    if ok[0]: break
    c.publish(f'elegoo/{SN}/{CID}/api_request', json.dumps({'id': 3301 + i, 'method': 1026, 'params': {'homed_axes': ax}}))
time.sleep(2); c.loop_stop(); print('OK' if ok[0] else 'MISSLYCKADES')
