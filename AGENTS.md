
- **Slicing endast i ElegooSlicer (Marc 2026-12-09):** aldrig OrcaSlicer. Orca avinstalleras efter Marcs UAC-ok; Orca-config ligger i zip E:\3D\orca-backup-20261209 och raderas inte utan Marcs ja.

- **Före-start-checklista (Marc 2026-12-10):** kolla fukt/torka filamentet före print (PLA 45–50 °C 4–6 h, aldrig över 55 °C; över 30 % fukt = torka). Filamenttabell i identitetsfilen; rullens etikett/ElegooSlicer-profil går före.

- **Töm plattan före varje start (Marc 2026-12-14, stående regel, alla utskrifter):** när en utskrift är klar frågas Marc på Telegram (med ljud) + mejl, t.ex. 'Chow chow är klar: töm plattan, svara klar när den är tom'. Nästa utskrift startas först efter hans svar OCH kamerakontroll av tom platta. Nästa jobb i kön startas aldrig automatiskt. I fliken Planerade utskrifter: status `vantar-tom` (väntar på att Marc tömmer plattan); `tools/planera-utskrift.mjs` lägger punkten överst i checklistan på varje ny planerad utskrift.

## Ändra aldrig storlek, antal, material eller profil utan ja (Marc 2026-12-16, STÅENDE REGEL, alla utskrifter)
Ändra ALDRIG storlek/skala (t.ex. halvera), antal, material eller profil utan att först ställa en tydlig ja/nej-fråga till Marc (Telegram med ljud + mejl) som säger exakt vad som ändras och varför, med gammal och ny storlek i mm. Gäller även när ändringen härleds ur äldre önskemål eller ur Boss uppdragstext. Inget svar = ingen ändring och ingen start. (CK-20261216-storleksregel)


## Alltid en riktigt stadig fot (Marc 2026-12-19, STÅENDE REGEL, alla utskrifter)
Inget skrivs ut med liten fot. Före varje start mäts lager 1 i G-koden med `print-planer/tools/fotkoll.py <gcode>`: modellens kontaktyta minst 5 x 5 mm, och foten inklusive brim minst 1/5 av höjden. Stöd räknas inte. Spetsiga eller runda modeller: brim 8 mm utan glapp runt om, planad spets eller raft, och halv fart de första 15 mm. `cc2-skicka.mjs` nekar uppladdning när kontrollen säger nej; skickas filen via ElegooSlicer körs kontrollen för hand. Planad spets ändrar höjden och kräver Marcs ja med gammal och ny höjd i mm. Bakgrund: hjärtat 71 mm stod på 2 x 2,5 mm och rubbades vid lager 78-84. (CK-20261219-fotregel)