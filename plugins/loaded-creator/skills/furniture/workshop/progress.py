"""Keeps what the hotel's page shows of clothes and furniture while they are being made: send/items.json and one picture of each. Written by draft, show and pack."""
import json,os
def keep(id,kind,title,picture=None,line='',ready=False):
    os.makedirs('send',exist_ok=True);f=os.path.join('send','items.json')
    try:l=[i for i in json.load(open(f,encoding='utf8')) if isinstance(i,dict) and i.get('id')]
    except(OSError,ValueError):l=[]
    if picture:
        from PIL import Image
        i=Image.open(picture).convert('RGB');i.thumbnail((1200,1200));i.save(os.path.join('send',id+'.jpg'),quality=82)
    new={'id':id,'kind':kind,'title':title,'line':line,'ready':bool(ready)}
    if any(i['id']==id for i in l):l=[new if i['id']==id else i for i in l]
    else:l.append(new)
    json.dump(l,open(f,'w',encoding='utf8'),indent=1,ensure_ascii=False)
def leave(todo):
    """Does the work and closes at once. Blender as a Python module can crash (Windows) or hang for ever (Linux) while it closes, long after the work is done."""
    import os,sys
    n=1
    try:n=todo() or 0
    except SystemExit as e:
        n=e.code or 0
        if isinstance(n,str):print(n,file=sys.stderr);n=1
    except BaseException:
        import traceback;traceback.print_exc()
    sys.stdout.flush();sys.stderr.flush();os._exit(int(n))
