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
 gl_Position=vp*vec4(p,1);
 world=p;
 st=uv;mode=m;
 vec3 N=normalize(mat3(model)*n);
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
 if(mode>5.5){float r=length(st-.5)*2.; C=vec4(.03,.02,.04,.77*(1.-smoothstep(.3,1.,r)));return;}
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
 vec3 low=mix(vec3(.94,.44,.25),vec3(1.,.7,.38),dusk);
 vec3 high=mix(vec3(.025,.056,.155),vec3(.18,.16,.33),dusk);
 float f=pow(clamp((1.-a.y)*1.67,0.,1.),2.8);
 C=vec4(mix(high,low,f)*(.93+.07*cos(a.x*5.+t*.2)),1.);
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
def spire(x,y,z,r):
 cyl(x,y+r*.45,z,r*.025,r*.92,gold,1,10)
 for i in range(3):orb(x,y+r*(.18+i*.23),z,r*(.113-i*.023),gold,1,12)
def dome(x,y,z,k):
 lathe(x,y,z,[(h*k,r*k)for h,r in [(0,.95),(.15,1.04),(.36,1.08),(.6,1.04),(.82,.93),(1.05,.71),(1.35,.26),(1.51,0)]],gold,1,64)
 for h,r in [(0,1),(.09,1.056),(.2,1.085)]:cyl(x,y+h*k,z,k*r,k*.052,cream,1,64)
 spire(x,y+1.48*k,z,k*.64)
def tower(x,y,z,k):
 for a,b,r,R,c,m in [(0,6,.56,.38,blue,0),(6,7,.48,.44,gold,1),(7,9,.34,.29,'277581',0),(9,9.9,.32,.28,light,2),(10,11.6,.42,0,gold,1)]:
  lathe(x,y,z,[(a*k,r*k),(b*k,R*k)],c,m,12)
 for h,r in [(1,.59),(5.9,.45),(6.2,.62),(6.95,.59),(7.16,.48),(8.8,.46),(9.9,.46)]:cyl(x,y+h*k,z,r*k,.145*k,gold,1,16)
 for i in range(8):
  a=i*T/8;cyl(x+.31*k*sin(a),y+9.45*k,z+.31*k*cos(a),.034*k,k,dark,0,6)
 spire(x,y+11.55*k,z,k*.58);bloom(x,y+9.45*k,z+.34*k,k*2,.68)
def arch(x,y,z,r,h):
 box(x,y+h*.5,z,r*2,h,.061,light,2)
 cyl(0,0,0,r,.07,light,2,24,tr(x,y+h,z)@rx(pi/2))
 box(x,y+h*.5,z+.045,.045,h+r*.8,.05,gold,1)
def lamp(k):
 lathe(0,0,0,[(0,.38*k),(.12*k,.42*k),(.21*k,.29*k),(.83*k,.29*k),(.97*k,.4*k),(1.1*k,.08*k)],gold,1,8)
 cyl(0,.54*k,0,.312*k,.68*k,light,2,8)
 for i in range(8):cyl(.316*k*cos(T*i/8),.54*k,.316*k*sin(T*i/8),.022*k,.72*k,gold,1,6)
 spire(0,1.06*k,0,.43*k);bloom(0,.6*k,.32*k,k*1.97,.71)
lamp(1);bake('lantern')
rnd=random.Random(890)
for i in range(105):
 x=rnd.uniform(-65,65);z=rnd.uniform(-65,-27);h=rnd.uniform(2,14);w=rnd.uniform(2,5)
 box(x,h/2,z,w,h,3,rnd.choice([dark,'263350','292647']))
 for j in range(8):
  box(x+rnd.uniform(-.4,.4)*w,rnd.uniform(1,h),z+1.53,.26,.46,.08,rnd.choice([gold,light,cream]),2)
bake('buildings')
box(0,1.3,0,19,2.6,10,blue)
for h,w,d in [(0,20,11),(2.6,19.5,10.4),(2.86,19.1,10.2)]:box(0,h,0,w,.2,d,gold,1)
for j in range(-7,8):
 x=j*1.28;arch(x,.1,5,.43,1.67)
 cyl(x+.64,1.22,5.2,.13,2.55,cream,1,12);bloom(x,1.52,5.16,1.9,.23)
for x in [-6.6,6.6]:
 cyl(x,3.35,0,2.17,1.1,'42706e',0);dome(x,3.86,0,1.83)
 for z in [-4,4]:tower(x*1.43,0,z,1.21 if z<0 else 1)
cyl(0,4,0,4.6,2.25,blue,0,64);dome(0,5,0,4.12)
for j in range(32):
 a=j*T/32;cyl(4.58*sin(a),3.99,4.58*cos(a),.135,1.48,light,2,10)
box(0,.505,5.54,7,1,1.45,'234046')
for j in range(5):box(0,j*.16,6.77-j*.3,8-j*.48,.18,.91,cream,1)
for x in [-2.8,2.8]:cyl(x,2.63,5.67,.32,4.5,cream,0)
box(0,4.79,5.56,6.36,.32,1.7,gold,1)
bake('mosque')
box(0,-.17,0,160,.32,160,'12253a',4)
bake('base')
for side in [-1,1]:
 for z in range(8,36,4):
  x=side*4.8;cyl(x,4,z,.38,8,'2a4b59',0,16)
  for y,r in [(.28,.64),(.62,.5),(6.74,.54),(7.1,.66),(7.48,.75)]:cyl(x,y,z,r,.22,gold,1,16)
  box(x,7.9,z,1.5,.56,4.1,blue)
  box(x,8.19,z,1.61,.12,4.2,gold,1)
  for s in [-1,1]:
   for a in np.linspace(0,pi/2,10):
    box(0,0,0,.64,.14,.36,gold,1,tr(x,5.35+2*sin(a),z+s*(2-2*cos(a)))@rx(a*s))
bake('court')
def bevel(x,y,z,w,h,d,r,c,m=0):
 box(x,y,z,w-2*r,h,d,c,m);box(x,y,z,w,h-2*r,d,c,m)
 for a in [-1,1]:
  for b in [-1,1]:cyl(0,0,0,r,d,c,m,24,tr(x+a*(w/2-r),y+b*(h/2-r),z)@rx(pi/2))
def disc(x,y,z,r,d,c,m=0):cyl(0,0,0,r,d,c,m,80,tr(x,y,z)@rx(pi/2))
def hand(l,w,c):
 box(0,l*.38,0,w,l,.024,c,1);disc(0,l*.86,0,w/2,.027,c,1)
disc(0,0,0,1.61,.55,gold,1);disc(0,0,.26,1.54,.19,dark);disc(0,0,.36,1.445,.04,ivory);face(0,0,.39,2.83,2.83)
for i in range(60):
 box(0,1.31,.405,.031 if i%5==0 else .015,.147 if i%5==0 else .08,.038,dark,0,rz(T*i/60))
for i in [-1,1]:
 orb(i*.91,-1.4,.04,.25,gold,1,24)
 M=tr(i*.91,1.35,0)@rz(-i*.58)
 cyl(0,0,0,.06,.68,gold,1,16,M)
 lathe(0,.12,0,[(0,.61),(.14,.57),(.34,.38),(.44,.08)],gold,1,40,M)
disc(0,0,.555,.103,.13,gold,1);bake('clock')
for n,(l,w,c) in enumerate([(.83,.099,dark),(1.34,.073,dark),(1.52,.027,'b53717')]):hand(l,w,c);bake('hand'+str(n))
bevel(0,1.36,0,4,2.82,.31,.14,blue);bevel(0,1.36,.15,3.93,2.76,.16,.12,gold,1)
for j in range(12):box(0,1.36,.24+j*.014,3.75,2.7,.012,cream)
for j in range(-3,4):
 M=tr(j*.48,2.64,.455)
 for a in np.linspace(0,T,22):
  cyl(0,0,0,.035,.084,gold,1,8,M@rx(a)@tr(0,0,.208))
face(0,1.36,.415,3.76,2.7);bake('cal')
face(0,-1.24,0,3.76,2.7);bake('leaf')
bevel(0,0,0,1.64,3.16,.188,.2,gold,1);bevel(0,0,.071,1.61,3.12,.085,.187,'030910')
face(0,0,.118,1.47,2.96);bevel(0,1.33,.123,.46,.112,.012,.05,'030509')
for y in [.6,.24]:box(-.837,y,.018,.044,.27,.068,cream,1)
bake('phone')
for j in range(16):box(0,-.165,-4.32+.56*j,8.66,.32,.552,wood if j%2 else '693425',5)
for x in [-3.73,3.73]:
 for z in [-3.1,3.1]:cyl(x,-1.7,z,.21,3,wood,5)
box(0,-4,0,58,.16,56,dark,4)
for i in [-1,1]:
 box(i*5.33,3,-4.4,4.0,13,.35,'0e373c')
 for x in [3.3,3.48,3.72,4.6,5.6]:
  cyl(i*x,3,-4.11,.072,13,gold,1,12)
 for j in range(21):
  a=j*pi/40;box(0,0,0,.32,.63,.62,gold,1,tr(i*3.34*cos(a),3.7+3.34*sin(a),-4.27)@rz(i*a))
box(0,-.36,-4.17,9,.32,.87,wood,5)
for x in [-2.35,2.35]:
 box(x,-1.46,-2.43,2.15,.22,1.94,wood,5)
 for i in [-1,1]:
  cyl(x+.94*i,-.74,-3.28,.105,4.84,gold,1,12)
  orb(x+.94*i,1.65,-3.28,.168,gold,1,16)
 box(x,.98,-3.3,1.92,.67,.19,'683224',5)
 for i in range(-3,4):cyl(x+.234*i,-.36,-3.28,.053,2.5,wood,5,10)
bake('room')
lathe(0,0,0,[(0,.38),(.025,.6),(.086,.82),(.13,.84),(.153,.81),(.09,.53),(.08,0)],ivory,0,56)
lathe(0,0,0,[(.141,.84),(.156,.84)],gold,1,56)
lathe(0,0,0,[(.105,.307),(.16,.39),(.26,.48),(.47,.56),(.72,.596),(.76,.57),(.66,.543),(.35,.37)],'167478',0,56)
cyl(0,.684,0,.557,.045,'381909',0,52)
for y,r in [(.175,.416),(.549,.58),(.595,.588),(.725,.6)]:lathe(0,0,0,[(y,r),(y+.023,r)],gold,1,56)
for i in range(24):
 a=T*i/24;box(0,0,0,.081,.081,.019,cream,1,ry(a)@tr(0,.42,.548)@rz(.785))
for j in range(25):
 a=j*pi/24;cyl(0,0,0,.055,.057,gold,1,8,tr(.525+.32*sin(a),.447+.24*cos(a),0)@rz(a))
bake('cup')
for i in [-1,1]:
 M=rz(i*.68);box(0,.9,0,.177,3.48,1.63,wood,5,tr(0,.77,0)@M@tr(0,-.9,0))
 for z in [-.78,.78]:box(0,0,z,.223,3.52,.09,gold,1,tr(0,.77,0)@M)
bevel(0,1.91,0,3.01,.31,2.17,.089,ivory)
for y in [1.735,2.08]:box(0,y,0,3.1,.1,2.29,blue)
for x in [-1.43,1.43]:box(x,2.14,0,.035,.024,2.066,gold,1)
for z in [-1,1]:box(0,2.14,z,2.87,.02,.034,gold,1)
for i in range(9):
 box(0,0,0,.94,.025,.94,gold,1,tr(0,2.14,0)@ry(i*T/36))
cyl(0,2.157,0,.438,.025,blue,0,32)
for i in range(12):orb(.337*sin(i*T/12),2.19,.337*cos(i*T/12),.055,gold,1,10)
for j in range(33):
 a=j*T/33;orb(1.18*sin(a),.115,1.45+.56*cos(a),.093,gold if j%11==0 else '1a8788',1,12)
bake('book')
shadow(0,.003,0,2.9,1.92);bake('shadow')
def font(n,style='b'):
 return ImageFont.truetype('/usr/share/fonts/truetype/'+{'b':'open-sans/OpenSans-ExtraBold.ttf','i':'noto/NotoSerifDisplay-BoldItalic.ttf','r':'open-sans/OpenSans-Semibold.ttf'}[style],int(n))
def words(d,x,y,s,size,c,f='b'):d.text((x,y),s,fill='#'+c,font=font(size,f),anchor='mm')
tex={}
def texture(key,im):
 tex[key]=ctx.texture(im.size,4,im.tobytes());tex[key].build_mipmaps();tex[key].repeat_x=False;tex[key].repeat_y=False
for i,(m,j) in enumerate([('JANUARI','MASEHI'),('MUHARAM','HIJRIAH')]):
 im=Image.new('RGBA',(1000,720),'#fff2cd');d=ImageDraw.Draw(im);d.rectangle((0,0,1000,188),fill='#146354' if i else '#b24835')
 words(d,500,107,j,85,'fff4dd');words(d,500,364,'1',325,'152a3d');words(d,500,610,m,121,'152a3d');texture(j,im)
im=Image.new('RGBA',(900,900),'#fff1ce');d=ImageDraw.Draw(im)
for i in range(1,13):words(d,450+331*sin(T*i/12),449-331*cos(T*i/12),str(i),79,dark)
im.putalpha(Image.new('L',im.size));ImageDraw.Draw(im.getchannel('A'))
mask=Image.new('L',im.size);ImageDraw.Draw(mask).ellipse((0,0,899,899),255);im.putalpha(mask);texture('jam',im)
for i in [0,1]:
 im=Image.new('RGBA',(540,1080),'#12373e');d=ImageDraw.Draw(im)
 for y in range(1080):
  k=sin(pi*y/1080);d.line((0,y,540,y),(12+int(k*8),25+int(k*80),45+int(k*53)))
 d.ellipse((139,168,401,430),'#ffdd98');words(d,270,287,'I',148,'8d442a','i');words(d,270,536,'Ibu',105,'fff9df')
 words(d,270,642,'Tersambung' if i else 'Memanggil…',49,'e2ffea','r')
 d.ellipse((185,800,355,970),'#cc463d' if i else '#26be85')
 d.arc((217,864,323,928),180,360,fill='white',width=17)
 for x in [218,296]:d.rounded_rectangle((x,882,x+25,912),7,fill='white')
 d.rounded_rectangle((177,1032,363,1040),4,fill='white');texture('call'+str(i),im)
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
def fireworks(t,x,y,z,r):
 if t<0 or t>2.74:return
 d=1-exp(-2.12*t);glow(x,y,z,r*1.8,.7*exp(-t*3))
 for i in range(117):
  a=i*2.4;w=r*(.67+.32*sin(i*33)**2);b=.8+.2*cos(t*16+i)
  for j in range(4):
   m=t-j*.053
   if m<0:continue
   e=w*(1-exp(-2.07*m));k=(1-smooth((t-1.04)/1.49))*b*(1.75-j*.39)
   glow(x+cos(a)*e,y+sin(a)*e-.78*m*m,z+sin(i*7)*e*.53,r*.061,k)
timeline=json.load(open('timeline.json'));S=timeline['S'];caps=timeline['caps']
def render(t,cover=False):
 global pts
 pts=[]
 i=max(j for j,s in enumerate(S[:-1]) if t>=s);u=t-S[i];p=u/(S[i+1]-S[i])
 out.clear();ctx.disable(gl.DEPTH_TEST|gl.BLEND);bg['t'].value=t;bg['dusk'].value=float(i in (6,9));sky.render(vertices=3);ctx.enable(gl.DEPTH_TEST)
 prog['fog'].value=.013
 if i==0:
  a=-.46+.78*p;D=31-14*p;camera([D*sin(a),10-5*p,D*cos(a)],[0,6.1,0],1.09,.055-.097*p)
  draw('buildings');draw('mosque');draw('base')
  for j in [-1,1]:draw('lantern',tr(j*3.24,.05,13)@scale(1.9))
  fireworks(t+.28,-7,14,-2,5);fireworks(t-.44,7,13,-3,4.3);fireworks(t-1.13,-1,18,-6,5.7);fireworks(t-1.88,-6,10,0,2.8)
 elif i in [1,2,3,6,8,9]:
  if i==1:
   a=-.68+1.03*p;D=7.9-3.06*p;camera([D*sin(a),3.54-1.91*p,D*cos(a)],[-.88*pow(p,2),.59+.25*(1-p),.41],1.19,.035*sin(p*T))
  if i==2:
   a=.49-.72*p;D=6.5-1.86*p;camera([D*sin(a),2.94-1.86*p,D*cos(a)],[0,1.41,0],1.12,-.06+.15*p)
  if i==3:
   a=-.45+.82*p;camera([6.75*sin(a),3.46-1.28*p,6.75*cos(a)],[0,1.21,0],1.17+.09*sin(T*p),.04*cos(pi*p))
  if i==6:camera([-2.3+3.1*p,5.3-3.68*p,5.85+p],[0,.71,-.45],1.16)
  if i==8:
   a=-.74+1.17*p;D=6.-1.87*p;camera([D*sin(a),4.6-2.28*p,D*cos(a)],[0,.83+.62*smooth(u/2),.23],1.31,.09*cos(pi*p))
  if i==9:camera([1.9-2.6*p,1.83+1.19*p,4.1+4.2*p],[0,.55+1.18*p,0],1.2)
  draw('buildings',tr(0,-4,0));draw('mosque',tr(0,-3.8,-16)@ry(.19)@scale(.86));draw('room');draw('base',tr(0,-3.85,0))
  for s in [-1,1]:draw('lantern',tr(2.9*s,.02,-1.49)@scale(1.68))
  if i in [1,6,9]:
   for j,(x,z) in enumerate([(-1.07,.58),(1.08,-.52)]):
    draw('cup',tr(x,0,z)@ry((j-1)*2.58+.71))
    for v in range(22):
     b=(v/22+t*.33)%1;glow(x+.13*sin(7*b+t*1.6+j),.76+1.36*b,z+.11*cos(6*b+t),.23+.48*b,.127*(1-b))
    draw('shadow',tr(x,0,z))
   if i!=1:draw('phone',tr(.69,.127,1.25)@ry(-.34)@rx(-pi/2)@scale(.59),'call1')
  if i==2:
   M=tr(0,1.6,0)@rx(-.094)
   draw('clock',M,'jam')
   for j,angle in enumerate([-.002,-.023,pi/30*(55+int(u)+smooth((u%1-.87)/.13))]):draw('hand'+str(j),M@tr(0,0,.431+.043*j)@rz(-angle))
   draw('shadow',scale(1.36))
  if i==3:
   M=rx(-.18);draw('cal',M,'HIJRIAH' if u>=2.49 else 'MASEHI')
   if u<3.02:draw('leaf',M@tr(0,2.6,.434)@rx(-pi*smooth((u-2.48)/1.01)),'MASEHI')
   draw('shadow',scale(1.39))
  if i==8:
   q=smooth((u-.21)/2.17);r=-1.52+1.23*q
   M=tr(0,.22+1.4*q+.08*sin(3*u)*q,.24)@ry(-.95+.96*q)@rx(r)@rz(.17*cos(u*1.5))
   draw('phone',M,'call'+str(int(u>2.87)))
   if u>2.87:
    for j in range(-9,10):
     for l in range(-2,3):
      po=M@[j*.052,-.547+l*.041*sin(11*u+j*.62),.136,1];pts.append([*po[:3],.17,.73,.59,.04])
   draw('shadow',scale(.7))
 elif i in [4,5,7]:
  if i==4:
   D=32-19*p;camera([2.10*cos(pi*p),2.2+1.66*p,D],[.41,3.66+p*1.41,0],.94,.064*cos(pi*p))
  if i==5:
   a=-.73+1.28*p;D=6.17-2*p;camera([D*sin(a),3.33+2.25*sin(p*pi),15+D*cos(a)],[0,1.35,15],1.02+.1*p,.069*sin(p*T))
  if i==7:
   camera([3.2-5.66*p,2.42+p,22-4.3*p],[0,2.28,11.5],1.09,-.032+.075*p)
  draw('buildings');draw('mosque');draw('base');draw('court')
  for s in [-1,1]:
   for z in [8,12,16,20,24,28]:
    draw('lantern',tr(3.86*s,.01,z)@scale(1.57))
  if i==5:
   draw('book',tr(0,0,15));draw('shadow',tr(0,0,15)@scale(1.59))
   for s in [-1,1]:draw('lantern',tr(s*2.15,0,14.07)@scale(1.48))
  if i==7:
   for j in range(3):
    h=smooth((u-.87-.68*j)/1.04)
    draw('lantern',tr(1.72*(j-1),.015+(.91+.39*(j==1)+.1*sin(u*3+j))*h,12+cos(j*pi)*.4)@ry(t*.91+j)@scale(1.38))
 for x,y,z in air:
  glow(x+.23*sin(t+y),((y+t*.31)%5),z+(14 if i in (4,5,7) else 0),.043+.037*sin(y+t)**2,.6)
 b=np.empty((len(stars),7),'f4');b[:,:3]=stars;b[:,3:6]=[.91,.82,.65];b[:,6]=.128+.079*np.sin(stars[:,0]+t*2)
 b=np.vstack([b,np.asarray(pts,'f4')]);pbuf.write(b.tobytes())
 ctx.enable(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE);out.depth_mask=False;pva.render(mode=gl.POINTS,vertices=len(b));out.depth_mask=True
 ctx.copy_framebuffer(resolve,out)
 return Image.frombytes("RGB",(W,H),resolve.read(components=3,alignment=1),'raw','RGB',0,-1)
if __name__=='__main__':
 for t in [0,1.7,3,3.8,7,10,12.7,14,17,20.3,23.1,25,28,31,34,40,44,46,49,51]:
  render(t).save('s'+str(t)+'.jpg',quality=92)
