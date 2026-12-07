# Startar Monopoly-fodralet pa CC2 (metod 1020): T0 = plats 1 vit, T1 = plats 2 svart. Marc OK + tom platta 2026-12-07.
import json, time, os, paho.mqtt.client as mqtt
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'server', '.printer.json'), encoding='utf-8-sig'))
FN = 'monopoly-vit-svart.gcode'
SN = cfg['sn']; CID = 'hund9_cc2'
c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, CID); c.username_pw_set(cfg['user'], cfg['password'])
def om(c, u, m):
    if 'api_status' not in m.topic: print('<-', m.topic.split('/')[-1], m.payload.decode()[:300])
def oc(c, u, f, rc):
    c.subscribe(f'elegoo/{SN}/{CID}/api_response'); c.subscribe(f'elegoo/{SN}/+/api_response'); c.subscribe(f'elegoo/{SN}/{CID}_req/register_response')
    c.publish(f'elegoo/{SN}/api_register', json.dumps({'client_id': CID, 'request_id': CID + '_req'})); time.sleep(2)
    p = {'storage_media': 'local', 'filename': FN, 'config': {'delay_video': False, 'printer_check': True, 'print_layout': 'A', 'bedlevel_force': False,
         'slot_map': [{'t': 0, 'canvas_id': 0, 'tray_id': 0}, {'t': 1, 'canvas_id': 0, 'tray_id': 1}]}}
    c.publish(f'elegoo/{SN}/{CID}/api_request', json.dumps({'id': 3103, 'method': 1020, 'params': p}))
c.on_connect = oc; c.on_message = om; c.connect(cfg['ip'], 1883); c.loop_start(); time.sleep(25); c.loop_stop()
