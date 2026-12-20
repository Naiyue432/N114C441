
import json, os, urllib.request, uuid, unreal
D = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(D, 'jobs.json')))
log = []
for fn, (fid, tok) in J.items():
    data = open(os.path.join(D, fn), 'rb').read()
    b = uuid.uuid4().hex
    body = (('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: image/png\r\n\r\n' % (b, fn)).encode() + data + ('\r\n--%s--\r\n' % b).encode())
    req = urllib.request.Request('https://api.notion.com/v1/mcp/file_uploads/%s/send' % fid, data=body, method='POST',
        headers={'authorization': 'Bearer ' + tok, 'Content-Type': 'multipart/form-data; boundary=' + b})
    try:
        r = urllib.request.urlopen(req, timeout=60); log.append('%s %s %s' % (fn, r.status, r.read()[:200]))
    except Exception as e:
        try: log.append('%s ERR %s %s' % (fn, e, e.read()[:300]))
        except Exception: log.append('%s ERR %s' % (fn, e))
open(os.path.join(D, 'upload_log.txt'), 'w').write('\n'.join(log))
unreal.log_warning('CLAUDE_UPLOAD_DONE')
