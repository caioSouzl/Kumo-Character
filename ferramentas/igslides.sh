#!/bin/bash
# uso: igslides.sh <url-do-post> <pasta>
set -e; mkdir -p "$2"; cd "$2"
yt-dlp --no-warnings --ignore-no-formats-error -J "$1" > j.json 2>/dev/null
python3 -I - <<'PY'
import json,urllib.request
d=json.load(open('j.json'))
es=d.get('entries') or [d]
print(d.get('uploader') or d.get('channel'),'| curtidas',d.get('like_count'),'| comentários',d.get('comment_count'),'| data',d.get('upload_date'),'| slides',len(es))
for i,e in enumerate(es,1):
    t=max(e.get('thumbnails') or [{}],key=lambda x:(x.get('width') or 0)*(x.get('height') or 0))
    u=t.get('url') or e.get('thumbnail')
    if u: urllib.request.urlretrieve(u,f'slide{i:02d}.jpg')
open('legenda.txt','w').write(d.get('description') or '')
PY
