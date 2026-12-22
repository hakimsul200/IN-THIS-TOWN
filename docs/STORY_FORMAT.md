# story.json – biçim (senaryoyla birlikte Claude yazar)

Her şey JSON'da tarif edilir; zip içinde hikayeye özel mekân yoktur. Ölçü birimi metre. Eksenler: **x** sağa, **y** yukarı, **z** varsayılan kameraya doğru. Konum `[x, z]` (yerde) ya da `[x, y, z]`. Açılar derece. Karakter `yaw 0` iken +z'ye (kameraya) bakar; "left" = −x, "right" = +x.

```
{ "version":1, "title":"...", "lang":"tr",      // lang boş bırakılırsa seste otomatik bulunur
  "cast":{...}, "objects":{...}, "places":{...}, "lines":[...] }
```

## cast – karakterler
`"gursel": { "look": {...}, "scale": 1, "words": ["gürsel"] }`
look: `skin shirt pants shoes sole hair accent` (#rrggbb) · `hairStyle`: shaggy|puffs|antennae|antenna1 · `print`: bolt|heart|ring|star|bow · `cheeks`: freckles|blush|none · `eyeScale` 0.9–1.2 · `belt`, `cuffs` (renk) · `acc`: `{hat:[ana,şerit], glasses:renk, bag:renk, apron:renk, backpack:[ana,şerit]}`

## objects – kendi nesnelerin (yastık, gitar, ateşböceği, poşet…)
`"pillow": { "words":["yastık","pillow"], "parts":[ {shape,size,pos,rot,color,rough,round,emissive,ei,opacity} ], "light":{"color","intensity","dist"} }`
- shape: `box` size [w,h,d] (round = köşe yuvarlama) · `sphere` size [r] ya da [rx,ry,rz] · `cylinder` / `cone` size [r,h]
- pos = parçanın nesne içindeki yeri; rot = derece [x,y,z]; emissive+ei = kendi ışığı (ateşböceği, ateş)
- **words**: seste bu kelimeler (kök, büyük/küçük fark etmez; "yastık" → yastığı, yastıklar) geçince kamera o nesneye kesilir. Nesne o sahnede yoksa sistem yakına koyar.

## places – mekânlar
`"sokak": { "mood":"golden", "ground":{"type":"grass","color":"#..."}, "items":[ ... ] }`
- ground.type: grass sand snow dirt concrete asphalt floor carpet water stone tile mud moss (color ile ezilir)
- mood: day golden dusk night cold lamp
- **bounds** (odalar için): `"bounds":[x0,z0,x1,z1,maxY]` kamera bu kutunun dışına çıkmaz (duvarın arkasına/tavanın üstüne geçmez). İç mekânda `wall` parçalarıyla dört yanı ve tavanı kapat.
- items: `{"part":"house", "pos":[x,z], "yaw":0, ...}` ya da `{"obj":"pillow","pos":[...]}`
- **scatter**: `{"part":"tree","scatter":{"count":12,"area":[x0,z0,x1,z1],"seed":3,"scale":[0.8,1.3],"vary":{"color":["#..","#.."]},"avoid":[[x0,z0,x1,z1]]}}`
- **row**: `{"part":"lamp","row":{"from":[x,z],"to":[x,z],"count":5,"align":true}}`

Parçalar (hepsinde `pos`, `yaw`, `s` ölçek; renk `color`):
| part | ek parametreler |
|---|---|
| patch | size [w,d], y, rough (yol, halı, çim şeridi) |
| disc | r, y (havuz, tabak) |
| house | w h d wall roof trim door garage tex(brick/siding) |
| building | w h d color lit(0–1 yanık pencere) |
| tree | kind: round/pine/palm/leafy · snow · leaf (çam) · leaves [3 renk] (leafy) · lean (palm) |
| bush flower rock | color |
| mountain | r h color snow(true/false) |
| hill | r color |
| cactus lamp hydrant | – |
| mailbox bin bench car tent | color |
| fence | from [x,z], to [x,z] |
| sign | w h color |
| campfire | (ışığı kendinden) |
| snowman | color = şapka |
| umbrella | a b (iki renk) |
| balloon | color h |
| bed | w d frame sheet blanket pillow |
| table | w d h color |
| chair | color |
| wall | from, to, h, thick, color |
| window | pos [x,y,z], w h glass |
| light | pos [x,y,z], color intensity dist (gece/iç mekân için; sahne başına ≤6) |
| box sphere cylinder cone | size, rot, color, rough, round, emissive, ei, opacity (her şeyi bunlarla yapabilirsin) |

## lines – senaryo satırları ve sahneler
```
{ "text":"Seste okunacak cümle(ler)",
  "shots":[ { "place":"sokak", "mood":"night",
     "cam":{ "focus":"gursel", "size":"medium", "angle":"front", "move":"push" },
     "actors":{ "gursel":{ "at":[0,0], "to":[3,0], "act":"walk", "face":"toward", "emo":"happy", "hold":"gitar" } },
     "objects":[ {"id":"ates","at":[2,1.2,0],"to":[4,1.4,0],"fly":true} ],
     "on":"yastık" } ] }
```
- **text** seste söylenecek metindir (altyazı seste ne duyulursa onu yazar; metin sadece eşleştirme ve yazım için).
- Bir satıra **istediğin kadar sahne** yaz; sistem her satırın süresini **0,5–1,0 sn'lik kesimlere** böler, az yazarsan kamera açısını değiştirerek çoğaltır, yürüyüş/uçuş kesimler arasında kesintisiz sürer.
- **on**: "bu sahne şu kelime söylendiği anda başlasın". `on` varsa kamera o kelimeyi gösterir (cam.focus nesneye çevrilir).
- **act**: idle walk run sneak skip wave cheer jump sit sleep lie point bend shock sad think clap dance fall hold play drum hug shrug hide kneel · `to` varsa yürür/koşar · **face**: cam left right away toward <derece> <başka karakter adı> · **emo**: happy joy shock sad sly love curious (angry/scared/excited vb. de olur) · **hold**: objects içindeki bir nesne (hand: "L"/"R")
- **cam.focus**: karakter adı | `"obj:nesne"` | `[x,y,z]` · **size**: extreme_close close medium full wide establishing · **angle**: front left right side back over_shoulder low high top az:<derece> · **move**: push pull orbit_left orbit_right pan_left pan_right rise fall drift handheld (kamera her zaman hareket eder)

## Otomatik düzeltmeler
Bilinmeyen act/emo/angle/move, eksik renk/size, tanımsız `hold`/parça: düzeltilir ve Telegram'da "N küçük sorun düzeltildi" denir. Tanımsız mekân/karakter/nesne adı, boş satır gibi şeyler çizimi durdurur ve nedeni yazılır.
