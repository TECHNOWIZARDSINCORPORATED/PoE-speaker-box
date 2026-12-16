import uuid
def T(): return str(uuid.uuid4())
def fmt(v): return f"{round(v,4):g}"
class FP:
    def __init__(s,name,descr,tags,attr,props=None):
        s.name,s.descr,s.tags,s.attr=name,descr,tags,attr; s.items=[]; s.props=props or {}
    def line(s,x1,y1,x2,y2,layer,w):
        s.items.append(f'(fp_line (start {fmt(x1)} {fmt(y1)}) (end {fmt(x2)} {fmt(y2)}) (stroke (width {w}) (type solid)) (layer "{layer}") (tstamp {T()}))')
    def rect(s,x1,y1,x2,y2,layer,w):
        for a in [(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)]: s.line(*a,layer,w)
    def text(s,kind,txt,x,y,layer,size=1.0,hide=False):
        h=" hide" if hide else ""
        s.items.append(f'(fp_text {kind} "{txt}" (at {fmt(x)} {fmt(y)}) (layer "{layer}"){h} (effects (font (size {size} {size}) (thickness {round(size*0.15,3)}))) (tstamp {T()}))')
    def tht(s,num,shape,x,y,size,drill,outer_only=False):
        options = " (remove_unused_layers) (keep_end_layers)" if outer_only else ""
        s.items.append(f'(pad "{num}" thru_hole {shape} (at {fmt(x)} {fmt(y)}) (size {fmt(size)} {fmt(size)}) (drill {fmt(drill)}) (layers "*.Cu" "*.Mask"){options} (tstamp {T()}))')
    def npth(s,x,y,d):
        s.items.append(f'(pad "" np_thru_hole circle (at {fmt(x)} {fmt(y)}) (size {fmt(d)} {fmt(d)}) (drill {fmt(d)}) (layers "*.Cu" "*.Mask") (tstamp {T()}))')
    def smd(s,num,x,y,w,h):
        s.items.append(f'(pad "{num}" smd roundrect (at {fmt(x)} {fmt(y)}) (size {fmt(w)} {fmt(h)}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15) (tstamp {T()}))')
    def write(s,path):
        props="".join(f'\n  (property "{k}" "{v}")' for k,v in s.props.items())
        body="\n  ".join(s.items)
        open(path,'w').write(f'''(footprint "{s.name}" (version 20221018) (generator pcbnew)
  (layer "F.Cu")
  (descr "{s.descr}")
  (tags "{s.tags}"){props}
  (attr {s.attr})
  {body}
)
''')
