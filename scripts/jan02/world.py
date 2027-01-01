import moderngl as gl,numpy as np,math,sys,os,time,json,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import sin,cos,tan,pi,sqrt,exp
from functools import lru_cache
from pathlib import Path
ctx=gl.create_standalone_context(backend="egl")
W=int(os.getenv('WIDTH','1080'));H=W*16//9
resolve=ctx.simple_framebuffer((W,H),components=4);out=ctx.simple_framebuffer((W,H),components=4,samples=2);out.use()
ctx.enable(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE)
T=pi*2
prog=ctx.program(vertex_shader="""#version 330
uniform mat4 vp,model;
uniform float wave,clock;
float swell(vec2 q){
 float b=q.y*.8+clock*1.41+sin(.45*q.x-clock*.7)*.75;
 return .36*sin(b)+.145*cos(2.4*b+q.x)+.067*sin(3.8*q.x+clock*2.3+q.y)+wave*3.7*exp(-.24*pow(abs(q.y+5.-clock*2.6),2.));
}
uniform vec3 eye;
in vec3 pos,n,col;
in float m;
in vec2 uv;
out vec3 color;
out vec2 st;
out float mode;
out vec3 world;
void main(){
 vec3 p=(model*vec4(pos,1)).xyz;
 if(m==7.)p.y+=.18*swell(p.xz);
 gl_Position=vp*vec4(p,1);
 world=p;
 st=uv;mode=m;
 vec3 N=normalize(mat3(model)*n);
 if(m==7.)N=normalize(vec3(swell(p.xz)-swell(p.xz+vec2(.08,0)),.44,swell(p.xz)-swell(p.xz+vec2(0,.08))));
 vec3 V=normalize(eye-p);
 vec3 L=normalize(vec3(-.72,1.,.62));
 vec3 R=normalize(vec3(.7,.45,-.6));
 float key=max(0.,dot(N,L)),edge=max(0.,dot(N,R)),rim=pow(1.-max(0.,dot(N,V)),3.);
 vec3 A=col*(vec3(.27,.28,.38)+key*vec3(.80,.64,.46)+edge*vec3(.19,.34,.54));
 if(m==1.){
 vec3 r=reflect(-V,N);
 A+=col*(.035+pow(abs(r.y),5.)*.26+.37*pow(max(.0,1.-abs(r.x-.2)),12.));
 A+=vec3(.64,.42,.16)*pow(max(0.,dot(N,normalize(V+L))),16.);
 }
 A+=vec3(.7,.37,.12)*pow(max(0.,dot(N,normalize(V+L))),64.)*.51;
 A+=rim*(vec3(.61,.33,.16)*key+vec3(.13,.30,.48)*edge);
 if(m==7.){
 A=mix(vec3(.02,.16,.235),vec3(.16,.58,.62),clamp(.2+.11*sin(p.x*3.+p.z),0.,1.));
 A+=vec3(.35,.36,.4)*pow(1.-abs(dot(V,N)),4.)+.72*pow(max(0.,dot(N,normalize(V+L))),55.);
 A=mix(A,vec3(.85,.95,.95),smoothstep(.44,.6,p.y-wave*3.23));
 }
 color=m==2.?col:A;
}""",fragment_shader="""#version 330
in vec3 color,world;
in vec2 st;
in float mode;
uniform vec3 eye;
uniform sampler2D sheet;
uniform float fog;
out vec4 C;
void main(){
 vec3 a=color;
 if(mode>2.5&&mode<3.5){vec4 pix=texture(sheet,st);if(pix.a<.5)discard;a=pix.rgb;}
 if(mode>3.5&&mode<4.5){
 vec2 z=abs(fract(world.xz*.42)-.5);
 a+=vec3(.07,.042,.018)*smoothstep(.486,.5,max(z.x,z.y));
 a=color*.33+vec3(.016,.055,.092);
 a+=vec3(.048,.038,.021)*smoothstep(.487,.5,max(z.x,z.y));
 a+=vec3(.61,.29,.05)*(.05+.67*pow(1.-abs(normalize(eye-world).y),3.))/(1.+world.x*world.x*.32);
 a+=vec3(.6,.27,.017)*exp(-1.4*abs(abs(world.x)-3.86))*exp(-2.*abs(fract(world.z*.25+.5)-.5));
 }
 if(mode>4.5&&mode<5.5)a=(color*.49+vec3(.27,.096,.018)*exp(-.4*abs(abs(world.x)-3.)-.55*abs(world.z+1.5)))*(.97+.03*sin(world.z*61.+sin(world.x*4.+world.z*21.)));
 if(mode>5.5&&mode<6.5){float r=length(st-.5)*2.; C=vec4(.03,.02,.04,.77*(1.-smoothstep(.3,1.,r)));return;}
 float f=1.-exp(-fog*length(eye-world));
 C=vec4(mix(a,vec3(.155,.23,.36),min(f,.89)),1.);
}""")
bg=ctx.program(vertex_shader="""#version 330
out vec2 a;
void main(){a=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(a*2.-1.,.9999,1);}""",fragment_shader="""#version 330
in vec2 a;
uniform float t;
uniform float dusk;
out vec4 C;
void main(){
 vec3 low=mix(vec3(.58,.68,.72),vec3(.98,.56,.27),dusk);
 vec3 high=mix(vec3(.018,.055,.115),vec3(.12,.14,.26),dusk);
 float f=pow(clamp((1.-a.y)*1.67,0.,1.),2.8);
float v=sin(a.y*42.+sin(a.x*6.-.25*t)+.6*sin(a.x*18.+a.y*24.+t*.3));
 C=vec4(mix(high,low,f)*(.91+.09*cos(a.x*5.+t*.2)+v*.045),1.);
}""")
sky=ctx.vertex_array(bg,[])
points=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
uniform float width;
in vec3 xyz,rgb;
in float radius;
out vec3 tint;
void main(){gl_Position=vp*vec4(xyz,1.);gl_PointSize=clamp(width*radius/gl_Position.w,1.,215.);tint=rgb;}""",fragment_shader="""#version 330
in vec3 tint;out vec4 C;
void main(){vec2 p=gl_PointCoord*2.-1.;float d=dot(p,p);float f=max(0.,1.-d);C=vec4(tint*f*f/(1.+d*10.),1.);}""")
pbuf=ctx.buffer(reserve=2000000,dynamic=True)
pva=ctx.vertex_array(points,[(pbuf,'3f 3f 1f','xyz','rgb','radius')])
points['width'].value=W
def I():return np.identity(4)
def tr(x=0,y=0,z=0):
 a=I();a[:3,3]=[x,y,z];return a
def rot(axis,u):
 a=I();i,j=(axis+1)%3,(axis+2)%3;a[i,i]=a[j,j]=cos(u);a[i,j]=-sin(u);a[j,i]=sin(u);return a
def rx(u):return rot(0,u)
def ry(u):return rot(1,u)
def rz(u):return rot(2,u)
def scale(k):return np.diag([k,k,k,1])
def norm(x):return x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-10)
def mat(p,name,m):p[name].write(m.T.astype('f4').tobytes())
def camera(eye,at,f=1.34,roll=0):
 a=norm(np.subtract(eye,at));b=norm(np.cross([0,1,0],a));c=np.cross(a,b)
 view=I();view[:3,:3]=[b,c,a];view=rz(roll)@view@tr(*-np.array(eye))
 proj=np.array([[2*f,0,0,0],[0,2*f*W/H,0,0],[0,0,-1.0006,-.10003],[0,0,-1,0]])
 vp=proj@view;mat(prog,'vp',vp);mat(points,'vp',vp);prog['eye'].value=tuple(eye)
@lru_cache(None)
def col(c):return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
cream='f8d697';gold='d19844';dark='142239';blue='11575f';light='ffdf89';wood='713721';ivory='ffe1ab';mint='4ab6ac'
batches=[];sprites=[];meshes={}
def add(v,n,c,m=0,uv=None,M=None):
 v=np.array(v,dtype=float).reshape(-1,3);n=np.broadcast_to(n,v.shape)
 if M is not None:v=v@M[:3,:3].T+M[:3,3];n=n@M[:3,:3].T
 a=np.empty((len(v),12),'f4');a[:,:3]=v;a[:,3:6]=n;a[:,6:9]=col(c);a[:,9]=m;a[:,10:]=0 if uv is None else uv;batches.append(a)
def bake(name):
 b=ctx.buffer(np.concatenate(batches).tobytes());meshes[name]=(ctx.vertex_array(prog,[(b,'3f 3f 3f 1f 2f','pos','n','col','m','uv')]),list(sprites));batches.clear();sprites.clear()
def box(x,y,z,w,h,d,c,m=0,M=None):
 p=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*[w/2,h/2,d/2]+[x,y,z]
 f=np.array([[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]])[:,[0,1,2,0,2,3]]
 add(p[f],np.repeat([[0,0,-1],[0,0,1],[-1,0,0],[1,0,0],[0,-1,0],[0,1,0]],6,axis=0),c,m,M=M)
def face(x,y,z,w,h,M=None,m=3):
 add([(x+i*w/2,y+j*h/2,z)for i,j in [(-1,1),(1,1),(1,-1),(-1,1),(1,-1),(-1,-1)]],[0,0,1],cream,m,[(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)],M)
def shadow(x,y,z,w,d):face(0,0,0,w,d,tr(x,y,z)@rx(-pi/2),6)
def lathe(x,y,z,P,c,m=0,N=48,M=None):
 a=np.arange(N+1)*T/N;v=np.array([np.stack([r*np.cos(a),a*0+h,r*np.sin(a)],1) for h,r in P])
 dh,dr=np.gradient(np.array(P,dtype=float),axis=0).T
 n=np.array([np.stack([b*np.cos(a),a*0-d,b*np.sin(a)],1) for b,d in zip(dh,dr)])
 ids=np.arange(len(P)*(N+1)).reshape(len(P),N+1)[:-1,:-1].reshape(-1,1)+[0,N+1,1,1,N+1,N+2]
 add(v.reshape(-1,3)[ids]+[x,y,z],norm(n.reshape(-1,3)[ids].reshape(-1,3)),c,m,M=M)
def cyl(x,y,z,r,h,c,m=0,N=32,M=None):
 lathe(x,y-h/2,z,[(0,0),(0,r),(h,r),(h,0)],c,m,N,M)
def orb(x,y,z,r,c,m=0,N=16,M=None):
 lathe(x,y,z,[(r*sin(t),r*cos(t))for t in np.linspace(-pi/2,pi/2,N//2+1)],c,m,N,M)
def bloom(x,y,z,r,k=1):sprites.append([x,y,z,k,k*.54,k*.16,r])
shadow(0,.003,0,2.9,1.92);bake('shadow')
def font(n,style='b'):
 return ImageFont.truetype('/usr/share/fonts/truetype/'+{'b':'open-sans/OpenSans-ExtraBold.ttf','i':'noto/NotoSerifDisplay-BoldItalic.ttf','r':'open-sans/OpenSans-Semibold.ttf'}[style],int(n))
def words(d,x,y,s,size,c,f='b'):d.text((x,y),s,fill='#'+c,font=font(size,f),anchor='mm')
tex={}
def texture(key,im):
 tex[key]=ctx.texture(im.size,4,im.tobytes());tex[key].build_mipmaps();tex[key].repeat_x=False;tex[key].repeat_y=False
def draw(name,M=I(),texture=None):
 a,b=meshes[name];mat(prog,'model',M)
 if texture:tex[texture].use(0)
 if name=='shadow':
  ctx.enable(gl.BLEND);ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);a.render();ctx.disable(gl.BLEND)
 else:a.render()
 for s in b:pts.append([*(M@[*s[:3],1])[:3],*s[3:6],s[-1]*np.linalg.norm(M[:3,0])])
def smooth(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
R=np.random.default_rng(24)
stars=R.uniform([-57,4,-70],[57,70,-42],(1400,3))
air=R.uniform([-4,0,-4],[4,5,2],(75,3))
def glow(x,y,z,r,k):pts.append([x,y,z,k,k*.53,k*.19,r])
# Moving sea, basalt formations, lantern gallery
x,z=np.meshgrid(np.linspace(-40,40,247),np.linspace(-55,35,280))
v=np.stack([x,0*x,z],2);ix=np.arange(x.size).reshape(x.shape)[:-1,:-1].reshape(-1,1)+[0,247,1,1,247,248]
add(v.reshape(-1,3)[ix],[0,1,0],'225477',7);bake('water')
def rock(x,y,z,r):
 a=tr(x,y,z)@ry(R.random()*6)@rz(R.uniform(-.24,.24))@np.diag([1,.86,1.3,1])
 lathe(0,0,0,[(-1.2*r,r),(-.3*r,r*1.12),(.35*r,r*.94),(.74*r,.53*r),(.91*r,.1*r),(.92*r,0)],R.choice(['495568','384655','535870','5b5959']),0,7,a)
# Mayak shoreline, sediment and buildings
lathe(0,0,0,[(-1.9,0),(-1.9,4),(-1.5,6),(.26,10),(.36,14),(.38,58)],'977053',N=100)
batches[-1][:,3:6]*=-1
for j in range(185):
 a=R.random()*T;r=R.uniform(10.5,24);rock(r*sin(a),.29,r*cos(a),R.uniform(.15,.9))
for j in range(-4,5):
 x=j*4;z=-16+R.uniform(-1,1);h=R.uniform(2.6,5)
 box(x,h/2,z,3.96,h,6,'925745' if j%2 else '526170')
 box(x,h,z,4,.14,6.18,dark)
 for k in range(5):
  for y in [1.3,2.4]:box(x-1.51+k*.76,y,z+3.01,.49,.5,.04,R.choice(['ffd08f','ff9156','192f43']),2)
for x,h in [(-4,10),(-1,8),(5,11)]:
 for k in range(8):cyl(x,4+h*(k+.5)/10,-16,.57-k*.024,h/10,'c54b36' if k%2 else 'eee4c8')
 bloom(x,4+h*.8,-16,.78,2)
for j in range(47):
 a=R.random()*T;r=R.uniform(22,36)
 lathe(r*cos(a),.2,r*sin(a),[(0,7),(4,5),(R.uniform(5,10),.15)],'334557',N=7)
bake('land')
# outfall
cyl(0,0,0,.75,8,'93745c',1,M=tr(0,1,-10)@rx(pi/2))
for z in [-9,-6.1]:
 cyl(0,0,0,.84,.2,'cf8551',1,M=tr(0,1,z)@rx(pi/2))
cyl(0,0,0,.62,.04,dark,M=tr(0,1,-5.98)@rx(pi/2))
for x in [-.69,.69]:box(x,-.15,-6.4,.18,2.4,.27,dark)
bake('pipe')
# striped measuring rod
for j in range(21):box(0,-1.85+j*.19,0,.25,.19,.18,'e44a30' if j%2 else 'fff0cc')
bake('rod')
for j in range(-7,8):
 for k in range(-7,8):
  x=j*.5;z=k*.5
  if x*x+z*z>15: continue
  r=R.uniform(.206,.25)
  box(x,-1.901,z,r*2,.085,r*2,R.choice(['b68658','a87c55','c69068','936344','a5734a']),M=tr(x,0,z)@ry(.088*sin(j*k))@tr(-x,0,-z))
for j in range(122):
 a=j*2.399;r=3.98*sqrt(j/122);rock(cos(a)*r,-1.85,r*sin(a),R.uniform(.03,.12))
bake('silt')
# open concrete cells
for k in [-1,1]:
 box(k*.89,0,0,.22,1.65,2,'b4b5a5')
 box(0,0,k*.89,1.56,1.65,.22,'cac3b5')
 for j in [-1,1]:
  cyl(k*.87,.88,j*.86,.048,.22,dark,1)
for j in range(33):
 box(R.uniform(-.94,.94),R.uniform(-.74,.74),1.003,.04,.045,.01,'90887d')
bake('cell')
for x in [-.87,.87]:
 for z in [-.87,.87]:cyl(x,6.9,z,.036,12,'f8b154',1,N=9)
box(0,2.1,0,2.14,.16,2.21,'f29a23')
for k in range(10):box(-.92+.205*k,2.1,1.11,.1,.15,.028,dark)
bake('lift')
for j in range(38):
 a=T*j/38
 orb(cos(a)*1.28,0,sin(a)*1.28,.057,'bbfbff',2,6)
bake('splash')
rock(0,0,0,1);bake('rock')
for j in range(900):
 r=9.8*sqrt(R.random());a=R.random()*T;rock(r*sin(a),.16,r*cos(a),R.uniform(.17,.57))
cyl(0,.02,0,9.9,.48,'685e55',N=96);bake('fill')
# groundwater station and sampling device
for j in [-1,1]:
 cyl(j*1.37,2,0,.094,4,'ed8e34',1)
box(0,4.04,0,3.25,.27,.35,'e5a03b')
cyl(0,.89,0,.63,.75,'469891',1)
cyl(0,1.28,0,.71,.14,'76b3a7',1)
cyl(0,1.36,0,.51,.04,dark)
cyl(0,0,0,.32,.35,'e0722f',1,M=tr(0,3.86,.21)@rx(pi/2))
bake('well')
cyl(0,0,0,.23,.97,'66d9d9',1)
for y in [-.45,.45]:cyl(0,y,0,.27,.13,'d5d7cc',1)
bake('sample')
cyl(0,.5,0,.023,1,cream);bake('wire')
timeline=json.load(open('timeline.json'));S=timeline['S'];caps=timeline['caps']
def render(t,cover=False):
 global pts
 pts=[]
 i=max(j for j,s in enumerate(S[:-1]) if t>=s);u=t-S[i];p=u/(S[i+1]-S[i])
 out.clear();ctx.disable(gl.DEPTH_TEST|gl.BLEND);bg['t'].value=t;bg['dusk'].value=float(i in (4,5));sky.render(vertices=3);ctx.enable(gl.DEPTH_TEST)
 prog['fog'].value=.019;prog['wave'].value=0;prog['clock'].value=t
 if i in [0,7,8]:
  a=.68-.84*p if i!=7 else -.81+p
  y=2.28-3.25*smooth((p-.06)/.94) if i!=8 else .05
  camera([5.55*sin(a),y+(3 if i==0 else 5.1),5.55*cos(a)],[0,y,0],1.11)
 if i==1 or i==6:
  a=-.36+.6*p
  camera([25*sin(a),17+10*p,25*cos(a)],[0,0,-2],.89)
 if i==2:camera([3.75-5*p,2.05+p,-1.1],[0,.65,-5.88],1.08)
 if i==3:camera([3-4*p,1.6+1.2*p,8],[0,-.36,3],1.13)
 if i==4:camera([1+1.9*p,2.6-1.3*p,3-2*p],[0,-1.9,0],1.01)
 if i==5:camera([-4+8*p,.3+1.6*p,5],[-2+4*p,-.49,0],.95)
 if i==9:camera([9-15*p,25-12*p,20],[0,0,-2],.86)
 if i in [10,11]:camera([(-2+4*p)*(1 if i==10 else -1),3.8+p,6+4*(i==11)*p],[0,2.1,0],1.17)
 draw('land')
 if i<=7:draw('pipe')
 for x,h in [(-4,10),(-1,8),(5,11)]:
  for k in range(22):
   b=(k/22+t*.23)%1;pts.append([x+b*b*5,4+h*.8+4*b,-16+sin(k)*.4,.093,.095,.1,1.3+2*b])
 level=-2.18 if i in [4,5,6,7,8] else -2.18*smooth(p) if i==3 else 0
 if i<8:draw('water',tr(0,level,0))
 if i==2:
  for j in range(230):
   k=(j/230+t*1.45)%1
   pts.append([.42*sin(j*2),.93-1.33*k*k+.16*sin(j),-5.95+1.69*k,.16,.12,.05,.16])
 if i==3:draw('rod',tr(0,0,3))
 if 4<=i<=6:
  draw('silt')
  for j in range(360):
   k=(j*.617+t*.36)%1
   b=.09 if i==4 else 1
   pts.append([-5+10*k,-1.8+b*(1+sin(j*5.2))*k*2.5,3*sin(j),.29,.17,.075,.08+b*.08])
 if i in [0,7,8]:
  M=tr(.17*sin(p*5),y,0)@ry(.11*cos(p*4))
  draw('cell',M)
  if i!=8:draw('lift',M)
  if i==0 and .49<p<.95:
   r=(p-.49)*2.2;draw('splash',tr(0,.07+.33*sin(r*pi),0)@scale(1+r))
  if i==7:draw('shadow',tr(.32,-1.87,-.1)@scale(1.5))
  if i==8:
   for j in range(55):
    k=max(0,min(1,(p-j*.013)*3.8));h=4.6*(1-k*k)
    x=sin(j*5.4);z=cos(j*2.1)
    draw('rock',tr(x*.67,h-.79+.036*j,z*.67)@ry(3*k+j)@scale(.34))
 if i>=9:
  draw('fill')
  if i>=10:
   draw('shadow',tr(.2,.74,0)@scale(1.22));draw('well')
   y=1.12+1.56*smooth(p) if i==10 else 2.68+.1*sin(t*2)
   draw('sample',tr(0,y,0));draw('wire',tr(0,y,0)@np.diag([1,3.9-y,1,1]))
 if pts:
  b=np.asarray(pts,'f4');pbuf.write(b.tobytes())
  ctx.enable(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE);out.depth_mask=False;pva.render(mode=gl.POINTS,vertices=len(b));out.depth_mask=True
 ctx.copy_framebuffer(resolve,out)
 return Image.frombytes("RGB",(W,H),resolve.read(components=3,alignment=1),'raw','RGB',0,-1)
