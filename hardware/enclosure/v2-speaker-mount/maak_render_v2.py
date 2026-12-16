import base64, json, sys
D = json.load(open('v2/v2_parts.json'))
b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()
views = {
 'achter':  dict(cam=[-60, -40, -150], lid=1, parts=0),
 'voor':    dict(cam=[ 90, -55, 140], lid=1, parts=0),
 'open':    dict(cam=[ 40, -70, 150], lid=0, parts=1),
}
for name, v in views.items():
    html = f"""<!DOCTYPE html><html><head><style>html,body{{margin:0;background:#eef0f2}}</style>
<script src="../node_modules/three/build/three.min.js"></script>
<script src="../node_modules/three/examples/js/loaders/STLLoader.js"></script></head><body><script>
const D={json.dumps(D)}, V={json.dumps(v)};
const W=1400,H=1000, r=new THREE.WebGLRenderer({{antialias:true,preserveDrawingBuffer:true}});
r.setSize(W,H); r.setClearColor(0xeef0f2); document.body.appendChild(r.domElement);
const s=new THREE.Scene(); s.add(new THREE.HemisphereLight(0xffffff,0x8a8f96,0.75));
const l=new THREE.DirectionalLight(0xffffff,0.6); l.position.set(80,120,160); s.add(l);
const l2=new THREE.DirectionalLight(0xffffff,0.35); l2.position.set(-120,-60,-160); s.add(l2);
const g=new THREE.Group(); s.add(g); const L=new THREE.STLLoader();
function add(b,col,z){{const geo=L.parse(Uint8Array.from(atob(b),c=>c.charCodeAt(0)).buffer); geo.computeVertexNormals();
 const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({{color:col,roughness:0.7,metalness:0.05,flatShading:true}})); m.position.z=z; g.add(m);}}
add("{b64('v2/v2_bak.stl')}",0x3a3f46,0);
if(V.lid) add("{b64('v2/v2_deksel.stl')}",0x4a5059,D.size[2]);
if(V.parts){{const p=D.pcb; const pcb=new THREE.Mesh(new THREE.BoxGeometry(p[3],p[4],p[5]),new THREE.MeshStandardMaterial({{color:0x1f6b3a}}));
 pcb.position.set(p[0]+p[3]/2,p[1]+p[4]/2,p[2]-p[5]/2); g.add(pcb);
 for(const q of D.parts){{let m; const mat=new THREE.MeshStandardMaterial({{color:q.c,roughness:0.5,metalness:q.metal||0}});
  if(q.cyl){{m=new THREE.Mesh(new THREE.CylinderGeometry(q.w/2,q.w/2,q.h,32),mat); m.rotation.x=Math.PI/2; m.position.set(q.X+q.w/2,q.Y+q.d/2,q.Z+q.h/2);}}
  else{{m=new THREE.Mesh(new THREE.BoxGeometry(q.w,q.d,q.h),mat); m.position.set(q.X+q.w/2,q.Y+q.d/2,q.Z+q.h/2);}} g.add(m);}}}}
g.position.set(-D.size[0]/2,-D.size[1]/2,-D.size[2]/2);
const c=new THREE.PerspectiveCamera(28,W/H,1,2000); c.position.set(...V.cam); c.up.set(0,1,0); c.lookAt(0,0,0);
r.render(s,c);
</script></body></html>"""
    open(f'v2/{name}.html', 'w').write(html)
