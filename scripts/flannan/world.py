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
 if(m==7.)p.y=swell(p.xz);
 gl_Position=vp*vec4(p,1);
 world=p;
 st=uv;mode=m;
 vec3 N=normalize(mat3(model)*n);
 if(m==7.)N=normalize(vec3(p.y-swell(p.xz+vec2(.08,0)),.08,p.y-swell(p.xz+vec2(0,.08))));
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
 A=mix(vec3(.02,.16,.235),vec3(.16,.58,.62),clamp(.18+p.y*.44,0.,1.));
 A+=vec3(.35,.36,.4)*pow(1.-abs(dot(V,N)),4.)+.72*pow(max(0.,dot(N,normalize(V+L))),55.);
 A=mix(A,vec3(.85,.95,.95),smoothstep(.42,.59,p.y-wave*3.23));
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
for j in range(132):
 a=R.random()*T;r=R.uniform(0,10);rock(cos(a)*r,2.9-.31*r,sin(a)*r*.79,R.uniform(.8,2.55))
cyl(0,4,0,4.8,.32,'666453')
lathe(0,4,0,[(0,2.42),(.6,2.31),(.7,2.1),(8.8,1.5),(9,1.7),(9.55,2.14)],'eee7d3')
for h,r in [(4.82,2.14),(12.78,1.58),(13.51,2.19),(13.8,2.22),(14.21,1.48),(16.44,1.56)]:
 cyl(0,h,0,r,.15,dark,1,52)
for j in range(24):
 a=ry(j*T/24)
 cyl(2.05,14.31,0,.033,1.12,dark,0,8,a)
 if j%2==0:cyl(1.31,15.38,0,.061,2.16,dark,1,8,a)
 for h in [14.26,14.86]:box(2.05,h,0,.06,.065,.56,dark,0,a)
lathe(0,16.48,0,[(0,1.6),(.35,1.2),(1.12,.17),(1.5,0)],'293842',1)
for j in range(4):
 for h in range(3):
  M=ry(j*pi/2);box(0,6.2+2.4*h,2.03-.16*h,.82,1.43,.21,dark,0,M);box(0,6.2+2.4*h,2.15-.16*h,.53,1.21,.04,'9f825c',1,M)
for j in (-1,1):
 M=tr(j*3.3,4.15,-.63)
 box(0,.88,0,2.65,1.74,3.25,'e1d6bd',0,M);box(0,.71,1.65,.78,1.43,.08,'14423b',0,M)
 for h in [-1,1]:box(.72*h,2,0,1.8,.18,3.55,'34353a',0,M@rz(-.39*h))
bake('island')
# Relief steamer with a curved bow
for j in range(23):
 z=j*.34-3.74;r=1.38*(1-(abs(z)/4.12)**2.8)
 box(0,.16,z,r*2,1.22,.38,'1b2933');box(0,.86,z,r*2,.18,.38,'a55c32')
box(0,1.5,0,2.12,1.2,3.6,'ded0a5');box(0,2.17,.55,2.6,.16,2.91,dark)
for j in range(-2,3):
 box(j*.37,1.73,1.81,.283,.52,.05,'ecb34e',2)
 for k in (-1,1):box(k*1.061,1.73,j*.6,.06,.45,.44,'192734')
cyl(0,2.9,-.87,.43,2.33,'b84825');cyl(0,3.94,-.87,.46,.52,dark)
for z in [-2.65,2.35]:
 cyl(0,3.28,z,.075,4.92,wood);box(0,4.98,z,2.73,.10,.1,wood)
 orb(0,5.72,z,.09,light,2);bloom(0,5.72,z,1.4)
bake('ship')
for j in range(17):box(j*.57-4.56,1,0,.54,.35,4.3,'766653')
for j in range(9):
 x=j*1.14-4.56
 cyl(x,.37,1.92,.16,2.9,wood);cyl(x,.37,-1.92,.16,2.9,wood)
box(0,1.75,-1.88,9.25,.13,.13,dark,1)
bake('pier')
for j in range(10):
 x=j*.96-4.3
 M=tr(x,1.12,0)@rz(.5*sin(j*2))
 cyl(0,.83,0,.073,1.76,'936b46',1,12,M)
 for y in [.7,1.65]:
  for q in range(6):
   r=x+q*.16;h=y+1.12+.38*sin(2.4*r)+.18*cos(4*r)
   box(0,0,0,.29,.103,.12,'846247',1,tr(r,h,.12*sin(3*r))@rz(.86*cos(2.4*r)-.62*sin(4*r)))
bake('rail')
rock(0,0,0,1.22);bake('stone')
for j in range(17):
 box(0,-.06,-3+.37*j,7,.12,.359,'714c36',5)
 box(0,.13+j*.27,-1.9,7,.262,.19,'506578')
for j in [-1,1]:
 box(j*1.47,1.87,-1.7,.19,3.8,.24,wood);box(j*1.45,1.83,-1.56,.09,3.57,.1,gold,1)
bake('room')
lathe(0,0,0,[(0,.8),(.13,.8),(.21,.61),(.79,.61),(.94,.75),(1,.35)],gold,1)
for i in range(13):
 r=.88-.32*abs(i-6)/6
 lathe(0,1+i*.114,0,[(0,.42),(.03,r),(.105,r-.084),(.112,.42)],'72beda',1)
for i in range(6):
 a=ry(i*pi/3);cyl(.93,1.75,0,.039,1.6,gold,1,10,a)
for h in [.25,.68,.96,2.53]:cyl(0,h,0,.97 if h>.9 else .648,.102,'af7839',1)
lathe(0,2.55,0,[(0,.92),(.21,.62),(.34,.2),(.35,0)],dark,1);bake('lens')
box(0,0,0,3,2,.17,wood);face(0,0,.1,2.81,1.82);bake('slate')
im=Image.new('RGBA',(900,583),'#183439');d=ImageDraw.Draw(im)
words(d,450,98,'CATATAN TERAKHIR',57,'b3cdc4')
for j in range(4):d.line((64,174+j*109,836,174+j*109),fill='#63918a',width=2)
words(d,450,260,'15 Desember',101,'fff6d2','i');words(d,450,394,'1900',90,'ffd384')
texture('log',im)
for x in (-1,0,1):
 cyl(0,0,0,.068,.35,gold,1,12,tr(x,2.68,-1.42)@rx(pi/2));orb(x,2.68,-1.25,.1,gold,1)
bake('hooks')
lathe(0,0,0,[(-2.36,.65),(-1.52,.46),(-.61,.49),(-.32,.58),(-.15,.32),(.08,.24),(.11,.09)],'d2892b',0,12,np.diag([1,1,.56,1]))
for j in [-1,1]:
 M=tr(.48*j,-.34,0)@rz(.2*j)
 cyl(0,-.68,0,.164,1.54,'b56a1e',0,16,M);cyl(0,-1.39,0,.174,.09,dark,0,16,M)
for h in range(5):orb(.038,-.5-h*.36,.29,.047,gold,1)
bake('coat')
timeline=json.load(open('timeline.json'));S=timeline['S'];caps=timeline['caps']
def render(t,cover=False):
 global pts
 pts=[]
 i=max(j for j,s in enumerate(S[:-1]) if t>=s);u=t-S[i];p=u/(S[i+1]-S[i])
 out.clear();ctx.disable(gl.DEPTH_TEST|gl.BLEND);bg['t'].value=t;bg['dusk'].value=float(i in (6,9));sky.render(vertices=3);ctx.enable(gl.DEPTH_TEST)
 prog['fog'].value=.013
 prog['wave'].value=float(i==9);prog['clock'].value=u if i==9 else t
 if i in [4,5,6]:
  prog['fog'].value=.015
  if i==4:
   camera([2.65-4*p,2.8-1.75*p,4.7-.7*p],[0,1.51,0],.98)
   draw('room');draw('shadow');draw('lens',ry(.3));glow(-.95+2*p,1.8,.91,.31,.74)
  if i==5:
   camera([-1.6+2*p,2.2-.93*p,4.15-1.38*p],[0,1.62,0],.82)
   draw('room');draw('slate',tr(0,1.62,0)@ry(.15-.29*p)@rz(-.07+.07*p),'log')
  if i==6:
   camera([-1.2+2.65*p,2.11,3.76-1.33*p],[-.56+1.31*p,2.12,-1.23],.97)
   draw('room');draw('hooks');draw('coat',tr(1,2.68,-1.23)@rz(.095*sin(t*2.9))@ry(.21*sin(t*2.1)));draw('shadow',tr(1,0,-1))
  for x,y,z in air:glow(x,y+t*.04-1,z,.026,.6)
 else:
  if i in [0,10,11]:
   a=-.58+.99*p if i==0 else 1.16-.87*p if i==10 else -.61-.84*p
   D=23-6*p if i==0 else 16+12*p if i==10 else 21+9*p
   camera([D*sin(a),4+6*p if i==0 else 17-9*p,D*cos(a)],[0,9,0],1.06,.047*sin(t))
  if i==1:
   a=-.77+1.12*p
   camera([13*sin(a),2.3+3.38*p,16-6*p+12*cos(a)],[0,2.77,16-6*p],1.04,.042*sin(2*t))
  if i==2:camera([3-6*p,2.5+p,16-3*p],[0,1.79,9],1.01)
  if i==3:camera([2,1.85,24-5*p],[0,4.3+6*smooth(u/1.5),11],.97)
  if i==7:camera([3.6-6*p,2.6+p,13.7-1.86*p],[.38,2.26,9],1.06,.105*sin(t))
  if i==8:camera([-2.9+4.4*p,3.1+1.7*p,14.25-p],[.1,2.23,9],1.15)
  if i==9:camera([2*sin(u),1.95+2.13*p,9+2*p],[0,2.7,1],.87,.09*sin(u*3))
  draw('water');draw('island',tr(0,0,-12) if i==9 else I())
  if i in [1,3]:
   z=16-p*6 if i==1 else 12
   draw('ship',tr(0,.28*sin(t*2.71),z)@ry(-.34)@rx(.07*cos(t*2.71))@rz(.11*sin(t*2)))
   for j in range(34):
    u0=(j/34+.45*t)%1;glow(.31+1.8*u0,4+2.5*u0,z-.93,.19+.66*u0,.19*(1-u0))
  if i==3:
   u0=min(1.83,u);x=-1+1.57*u0;y=3.2+11*u0-3*u0*u0
   for j in range(60):
    k=max(0,u0-.009*j);glow(-1+1.57*k,3.2+11*k-3*k*k,12,.42,.37*(1-j/60)*exp(-max(0,u-1.83)*2))
   glow(x,y,12,3.5,3*exp(-max(0,u-1.83)*2))
   for j in range(96):
    a=j*2.4;g=max(0,u-1.71);r=(2+sin(j))*g
    glow(x+r*cos(a),y+r*sin(a)-2.3*g*g,12+g*cos(j),.21,1.34*exp(-g*1.94))
  if i in [2,7,8]:
   draw('pier',tr(0,0,9))
   if i in [7,8]:draw('rail',tr(0,0,8.22))
   if i==8:
    k=smooth((u-1)/1.5);draw('stone',tr(-.98+1.71*k,2.36+.14*sin(pi*k),9.28)@rz(-.82*k))
  if i==9:
   for j in range(480):
    z=-5+u*2.6+sin(j)*.86;h=(t*2.5+j*.051)%1
    pts.append([5*sin(j*1.85),3.4+4*h*(1-h)*(1+cos(j)),z+h,.56,.72,.86,.087])
 if pts:
  b=np.asarray(pts,'f4');pbuf.write(b.tobytes())
  ctx.enable(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE);out.depth_mask=False;pva.render(mode=gl.POINTS,vertices=len(b));out.depth_mask=True
 ctx.copy_framebuffer(resolve,out)
 return Image.frombytes("RGB",(W,H),resolve.read(components=3,alignment=1),'raw','RGB',0,-1)
