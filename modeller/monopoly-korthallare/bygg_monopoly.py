# -*- coding: utf-8 -*-
"""Monopoly tap-to-pay-fodral (MakerWorld 3009743, profil 3380113, Kangaroo, remix av Delfino, Standard Digital File License: eget bruk).
Marc 2026-12-07: svart och vitt. Kropp (filament 1, original gul) -> VIT, Monopoly-grafik (filament 2) -> SVART.
Bambu-filens objekt/delar behalls; Elegoo-installningar fran Marcs sparade korthallarprojekt (uno v3).
Designerns varden: 0,20 mm, 2 vaggar, 15 % fyllning, inget stod. Korning: python bygg_monopoly.py
"""
import zipfile, json, re
SRC = 'original/Monopoly+Card+Sleeve+100.3mf'
BEH = '../uno-korthallare/uno-reverse-kreditkortshallare-svart-v3.3mf'
UT = 'monopoly-korthallare-vit-svart-v1.3mf'
s = zipfile.ZipFile(SRC); b = zipfile.ZipFile(BEH)
c = json.loads(b.read('Metadata/project_settings.config'))
n = len(c['filament_colour'])
assert n == 2, n
c['filament_colour'] = ['#FFFFFF', '#000000']; c['default_filament_colour'] = ['', '']
c['filament_settings_id'] = ['Marc - Elegoo PLA vit kort', 'Elegoo PLA+ @ECC2']
c['nozzle_temperature'] = ['215', '220']; c['nozzle_temperature_initial_layer'] = ['220', '220']
c['filament_map'] = ['1', '1']
c.update({'layer_height': '0.2', 'wall_loops': '2', 'sparse_infill_density': '15%', 'enable_support': '0'})
sm = s.read('3D/3dmodel.model').decode('utf-8')
bm = b.read('3D/3dmodel.model').decode('utf-8')
mm = re.match(r'.*?(?=<resources>)', bm, re.S).group(0) + re.search(r'<resources>.*?</build>', sm, re.S).group(0) + '\n</model>\n'
mm = re.sub(r'(<metadata name="Title">)[^<]*', r'\g<1>Monopoly korthallare vit svart', mm)
mm = re.sub(r'(<metadata name="(Designer|ProfileTitle|ProfileUserName|License|Origin)">)[^<]*', r'\g<1>', mm)
ms = s.read('Metadata/model_settings.config').decode('utf-8')
ms = re.sub(r'\s*<BambuStudioShape[^>]*/>', '', ms)
ms = re.sub(r'\s*<metadata key="filament_volume_maps"[^>]*/>', '', ms)
with zipfile.ZipFile(UT, 'w', zipfile.ZIP_DEFLATED) as o:
    for nm in s.namelist():
        if nm.startswith('Auxiliaries/') or nm in ('Metadata/slice_info.config', 'Metadata/filament_sequence.json') or nm.endswith('.png'):
            continue
        if nm == 'Metadata/project_settings.config': o.writestr(nm, json.dumps(c, indent=4, ensure_ascii=False))
        elif nm == '3D/3dmodel.model': o.writestr(nm, mm)
        elif nm == 'Metadata/model_settings.config': o.writestr(nm, ms)
        else: o.writestr(nm, s.read(nm))
print('klar', UT)
