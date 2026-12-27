import React from 'react'
import {G,DASAR as bg,AKSEN as mint,AWAS as gold,TINTA as white,AIR as deep,FONT} from './gayaDokumenter'
const muted='#99b7bd',line='#35535a',tau=2*Math.PI
const cl=(x:number)=>Math.min(1,Math.max(0,x)),ease=(x:number)=>cl(x)**2*(3-2*cl(x))
const txt=(x:number,y:number,s:string,n=46,color=white)=><text x={x} y={y} fontSize={n} fill={color} textAnchor="middle" fontFamily="Arial, sans-serif" fontWeight="bold">{s}</text>
const path=(d:string,c=mint,w=8,dash='')=><path d={d} stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" fill="none" strokeDasharray={dash}/>
const dot=(x:number,y:number,r:number,c=mint)=><circle cx={x} cy={y} r={r} fill={c}/>
const seq=(n:number,f:(i:number)=>React.ReactNode)=>Array.from({length:n},(_,i)=><g key={i}>{f(i)}</g>)
const clock=(x:number,y:number,r:number,v:number,c:string)=><g transform={'translate('+x+' '+y+') scale('+r/150+')'}>
 {dot(0,0,156,c)}{dot(0,0,145,bg)}
 {seq(12,i=><g transform={'rotate('+i*30+')'}>{path('M0 -122 V-108',white,6)}</g>)}
 <g transform={'rotate('+v*60+')'}>{path('M0 18 V-97',c,8)}</g>
 <g transform={'rotate('+v*5+')'}>{path('M0 0 V-68',white,12)}</g>{dot(0,0,10,c)}</g>
const rocket=(x:number,y:number,t:number,rev=false)=><g transform={'translate('+x+' '+y+') scale('+(rev?-1:1)+' 1)'}>
 <path d="M-62 -17 L-132 0 L-62 17Z" fill={gold} transform={'scale('+(1+.09*Math.sin(t*18))+' 1)'}/>
 <path d="M-20 -18 L-71 -52 L-59 0 L-71 52 L-20 18Z" fill={mint}/>
 <path d="M-60 -24 Q18 -48 85 0 Q18 48 -60 24Z" fill={white}/>{dot(13,0,19,deep)}{dot(13,0,12,mint)}</g>
const earth=(x:number,y:number,r:number)=><g transform={'translate('+x+' '+y+') scale('+r/100+')'}>{dot(0,0,104,'#346b84')}{dot(0,0,99,'#175672')}<path d="M-93 -31Q-64 -98 -9 -96L22 -70L-28 -37L-14 2L-55 -5Z M-14 17L37 27L10 63L-8 92Z M54 -68Q104 -25 91 27L61 20L36 -21Z" fill={mint}/></g>
export const Waktu:React.FC<G>=({t,d,mode})=>{
const i=Number(mode),p=cl(t/d),a=ease(p*1.6),b=ease((p-.42)*2),q=(t*.45)%1
const titles=['Lahir beda lima menit','Ulang tahun ke-20','Satu foto setiap tahun','Ke mana empat tahun itu?','Relativitas khusus  •  1905','Jam dari dua cermin','Satu pantulan penuh','Dilihat dari Bumi','Jalur mana lebih panjang?','Laju cahaya di ruang hampa','Satu detak, dua durasi','Apa yang kamu rasakan?','Dilatasi waktu','Pergi dan pulang','Bukankah Bumi juga bergerak?','Titik balik','Ketemu lagi','Satu anak tangga','Pengaruh gravitasi','Percobaan jam atom  •  2010','Navigasi satelit','Efek kecepatan','Efek gabungan','Sepersejuta detik','Bisa kembali ke kemarin?','Analogi lubang cacing','Bisakah kita melewatinya?','Empat tahun itu ke mana?','Kamu mau berangkat?']
let body:React.ReactNode
if(i<4||i===16||i===27){
 const album=i===2||i===3||i===27
 body=<>{seq(2,j=>{
 const x=535+j*850,c=j?gold:mint,N=j?10:6
 return <>{txt(x,300,j?i<2?'Kembarmu':'Kembar di Bumi':i<2?'Kamu':'Kamu di pesawat',45)}
 {album?seq(N,k=><g opacity={ease((p*1.65-k/N)*6)} transform={'translate('+(x-248+k%5*124)+' '+(416+Math.floor(k/5)*160)+')'}><rect x="-53" y="-63" width="106" height="129" rx="7" fill={white}/><rect x="-44" y="-54" width="88" height="87" fill={deep}/>{dot(0,-21,18,c)}<path d="M-34 30Q0 -26 34 30" fill={c}/>{txt(0,58,String(21+k),23,bg)}</g>):clock(x,495,148,t*(i===16?N/10:1)+j*5/6,c)}
 {txt(x,775,album?Math.min(N,Math.ceil(p*1.65*N))+' foto':i===0?(j?'08.05':'08.00'):i===1?'20 tahun':(j?'30':'26')+' tahun',73)}</>})}</>
}else if(i>=5&&i<=10){
 const light=(x:number,dx:number,s:string)=>{const f=(t*.42)%1,X=x+dx*(f-.5),Y=700-320*(1-Math.abs(2*f-1));return <>
 {path('M'+(x-dx/2)+' 700 L'+x+' 380 L'+(x+dx/2)+' 700',line,6,'10 15')}
 {path('M'+(x-dx/2)+' 700 '+(f>.5?'L'+x+' 380 ':'')+'L'+X+' '+Y,gold,8)}
 {[365,715].map(y=><rect key={y} x={X-93} y={y-11} width={186} height={22} rx={10} fill={white}/>)}
 {dot(X,Y,32,'#ffb35c3d')}{dot(X,Y,13,gold)}{txt(x,821,s,41)}</>}
 body=i===9?<>{earth(300,565,117)}{path('M440 565H1640',line,4)}{dot(440+1200*(t%1),565,16,gold)}{txt(960,380,'≈ 300.000 km/detik',100)}{txt(960,767,'Sama bagi kedua pengamat',46)}</>:i<7?light(960,0,i===5?'Cermin bawah':'Detak ke-'+(Math.floor(t*.42))):i===7?light(960,980,'Pesawat bergerak ke kanan  →'):<>{light(470,0,'Dari pesawat')}{light(1370,600,'Dari Bumi')}</>
}else if(i===11){
 body=<>{clock(540,530,195,t,mint)}{path('M890 550h120l42 -65 43 145 58 -245 50 165h400',line,9)}<g transform={'translate('+(890+710*(t%1))+' 550)'}>{dot(0,0,12,gold)}</g>{txt(1260,752,'Detak jantung tetap terasa biasa',39)}</>
}else if(i<=15||i===24||i===28){
 const f=i===15?.32+.36*ease(p):ease(p),x=320+1230*(1-Math.abs(2*f-1))
 body=<>{earth(310,533,110)}{dot(1580,533,45,gold)}{path('M420 470H1520 M420 596H1520',line,4,'14 15')}{rocket(x,533-64*Math.tanh((.5-f)*40),t,p>.5)}
 {txt(310,739,'Bumi')}{txt(1580,739,'Tujuan')}
 {txt(960,325,i===12?'80% kecepatan cahaya':i===13?'Bumi   5 + 5 = 10 tahun':i===15?'Berganti arah':i===28?'Tiket sekali jalan':'Pergi   →',56)}
 {txt(960,763,i===13?'Pesawat   3 + 3 = 6 tahun':i===12?'Contoh ideal':'←   Pulang',44,muted)}</>
}else if(i<=19){
 const y=605-190*a
 body=<>{path('M280 760H960V'+(y+155)+'H1640',muted,8)}{clock(590,605,138,t,mint)}{clock(1340,y,138,t+.10*a,gold)}
 {path('M1010 760V'+(y+155),gold,5,'8 10')}{txt(1170,680,i===19?'33 cm':'Lebih tinggi',42)}{txt(1340,210,i===17?'':'Sedikit lebih cepat',33)}{txt(960,854,'Selisih detak diperbesar untuk ilustrasi',32,muted)}</>
}else if(i<=23){
 body=i===23?<>{path('M350 555H1570',line,5)}{seq(7,j=>dot(350+j*203,555,8,white))}{dot(350+1218*q,555,21,gold)}{txt(960,394,'1 mikrodetik',92)}{txt(960,742,'Sinyal radio menempuh ±300 meter',52)}</>:<>{earth(550,536,165)}<circle cx={550} cy={536} r="293" stroke={line} strokeWidth="4" fill="none"/><g transform={'translate('+(550+293*Math.cos(t*.34))+' '+(536+293*Math.sin(t*.34))+') rotate(25)'}><rect x="-106" y="-21" width="212" height="42" fill={mint}/><rect x="-25" y="-41" width="50" height="82" fill={white}/></g>
 {txt(1325,348,'Gerak     −7 µs',60)}{i===22&&<g opacity={a}>{txt(1325,485,'Gravitasi   +45 µs',60)}{path('M1010 551H1640',muted,4)}<g opacity={b}>{txt(1325,672,'+38 µs / hari',81)}{txt(1325,746,'GPS tanpa koreksi',36,muted)}</g></g>}</>
}else{
 const dx=510-408*ease((p-.2)*1.9),h=Math.sqrt(510**2-dx**2),y=575-h*.52
 body=<>{seq(2,j=><g transform={'translate(960 '+y+') scale('+(j?1:-1)+' 1)'}><path d={'M0 '+h+'L'+dx+' 0l100 -106L100 '+(h-106)+'Z'} fill={j?'#157564':'#1d4e5c'} stroke={mint} strokeWidth="4"/></g>)}
 {path('M'+(960-dx)+' '+y+'H'+(960+dx),gold,6,'12 14')}{dot(960-dx,y,19,white)}{dot(960+dx,y,19,white)}{txt(960-dx,y-56,'A')}{txt(960+dx,y-56,'B')}{txt(960,858,i===25?'Dua titik pada satu lembar kertas':'Masih berupa hipotesis',41)}</>
}
return <svg width="1920" height="1080" style={{background:bg}}>{seq(72,j=>dot(62+(j*379)%1800,58+(j*127)%872,1.7+Math.sin(j+t),line))}{txt(960,143,titles[i],67)}{body}</svg>
}
