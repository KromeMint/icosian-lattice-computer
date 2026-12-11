#!/usr/bin/env python3
"""Independent residency study: distinguish fixed pins from movable owned payloads."""
import inspect
import audit_v31 as a


def run(pins, mobile=False, limit=80000, seed=2704):
    code=inspect.getsource(a.live)
    code=code.replace('def live(seed,steps,width,loss,plates,pins):','def live(seed,steps,width,loss,plates,pins):')
    needle='    ns=dict(echo.ns,flip=flip);exec(source,ns)'
    assert code.count(needle)==1
    code=code.replace(needle, '''    source=extend(source,mobile)
    ns=dict(echo.ns,flip=flip,diagnose=diagnose);exec(source,ns)''')
    code=code.replace('False,80000,lease_ticks','False,limit,lease_ticks')
    ns=dict(a.__dict__,extend=extend,diagnose=diagnose,mobile=mobile,limit=limit)
    exec(code,ns)
    return ns['live'](seed,20,128,.2,1,pins)


def extend(source,mobile):
    def patch(old,new):
        nonlocal source
        assert source.count(old)==1,old
        source=source.replace(old,new)
    if mobile:
        patch('if cell is None or cell[1] is None or i in pinned:continue','if cell is None or cell[1] is None:continue')
        patch('owner,digits=cell;anchor=owner[1][0]\n                    r=records[anchor];assert r is not None and r[3][owner[2]]==owner\n                    block=owner[2];pos=r[2][block].index(i)', '''owner,digits=cell
                    if i in pinned:
                        anchor=owner[1];r=None;block=pos=None
                    else:
                        anchor=owner[1][0];r=records[anchor];assert r is not None and r[3][owner[2]]==owner
                        block=owner[2];pos=r[2][block].index(i)''')
        patch('assert p.cells[i]==cell and p.cells[j] is None and r[2][block][pos]==i\n                    owner,digits=cell;out,*_=execute([(i,j,owner[1][0],digits)],[(duration,[(0,path)])],8)\n                    assert out[0]==digits and j%120 in SUP[owner[1][0]]\n                    ids=list(r[2][block]);ids[pos]=j;blocks=list(r[2]);blocks[block]=tuple(ids);r[2]=tuple(blocks)', '''assert p.cells[i]==cell and p.cells[j] is None
                    owner,digits=cell;anchor=owner[1] if r is None else owner[1][0]
                    out,*_=execute([(i,j,anchor,digits)],[(duration,[(0,path)])],8)
                    assert out[0]==digits and j%120 in SUP[anchor]
                    if r is None:
                        assert pinned.pop(i)==cell;pinned[j]=cell;st['pin_moves']+=1
                    else:
                        assert r[2][block][pos]==i
                        ids=list(r[2][block]);ids[pos]=j;blocks=list(r[2]);blocks[block]=tuple(ids);r[2]=tuple(blocks)''')
    patch('    else:print(\'INCOMPLETE\',seed,counts,p.used,dict(st),flush=True)', '''    else:
        diagnose(p,records,counts,repair,pinned,now)
        print('INCOMPLETE',seed,counts,p.used,dict(st),flush=True)''')
    return source


def diagnose(p,records,counts,repair,pinned,now):
    from collections import Counter
    from predict_v22 import SUP
    print('DIAG',now,'free',120*p.active-p.used,'states',dict(Counter(z for r in records if r is not None for z in r[4])),'pins',sorted(pinned),flush=True)
    if repair is None:return
    lane,support,retired,need=repair
    free={i for i,c in enumerate(p.cells) if c is None}
    # Terminal snapshot only; retired descriptor may have moved since grant.
    print('REPAIR',lane,'need',need,'grant_retired',len(retired),'free_inside',len(free&support),'pins_inside',len(set(pinned)&support),flush=True)
    for i in sorted(support-free-retired):
        owner,digits=p.cells[i];anchor=owner[1] if i in pinned else owner[1][0]
        opts=[j for j in free-support if j%120 in SUP[anchor]]
        print('OBSTRUCTION',i,'anchor',anchor,'pin',i in pinned,'written',digits is not None,'destinations',len(opts),flush=True)


if __name__=='__main__':
    import sys
    run(int(sys.argv[1]),bool(int(sys.argv[2])),int(sys.argv[3]) if len(sys.argv)>3 else 80000)
