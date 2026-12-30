#version 330 compatibility
// The lift. Camera and animation channels are evaluated in Blood.
// Analytic architecture, with an SDF for our little CRT and its moving joints.
uniform float hero,portrait,time,door,travel,stepPhase,walking,blink,zoom,look,scan,closeUp;
const vec3 brass=vec3(.94,.58,.23),light=vec3(1.,.78,.48),red=vec3(1.,.045,.022);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float hash(vec2 p){vec3 f=fract(p.xyx*vec3(.1031,.103,.0973));f+=dot(f,f.yzx+33.33);return fract((f.x+f.y)*f.z);}
float noise(vec2 p){vec2 i=floor(p),a=fract(p);a=a*a*(3.-2.*a);return mix(mix(hash(i),hash(i+vec2(1,0)),a.x),mix(hash(i+vec2(0,1)),hash(i+1.),a.x),a.y);}
float box(vec3 p,vec3 b,float r){vec3 a=abs(p)-b+r;return min(max(max(a.x,a.y),a.z),0.)+length(max(a,0.))-r;}
float rect(vec2 p,vec2 b,float r){vec2 a=abs(p)-b+r;return min(max(a.x,a.y),0.)+length(max(a,0.))-r;}
float line(vec2 p,vec2 a,vec2 b){vec2 v=b-a;return length(p-a-v*sat(dot(p-a,v)/dot(v,v)));}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec2 U(vec2 a,float d,float id){return a.x<d?a:vec2(d,id);}
vec3 center;
float phase,roll;
vec3 local(vec3 p){
    p-=center;p.xy=rot(roll)*p.xy;p.xz=rot(.055*sin(time*2.3)+.15*look)*p.xz;
    p.yz=rot(-.07+.05*walking*sin(phase*2.)+.12*look)*p.yz;return p;
}
vec2 bot(vec3 p){
    vec3 q=local(p);
    vec2 d=vec2(box(q,vec3(.77,.61,.46),.17),1.);
    d=U(d,box(q-vec3(0,.025,.43),vec3(.68,.495,.064),.061),2.);
    vec3 f=q-vec3(0,.028,.468);f.z+=.078*dot(f.xy,f.xy);
    d=U(d,box(f,vec3(.628,.444,.078),.076),3.);
    float side=sign(p.x-center.x);
    vec3 b=p-center;
    b.x=abs(b.x);
    float w=sin(phase)*side*walking;
    float lift=max(0.,cos(phase)*side)*walking;
    vec3 arm=b-vec3(.784,-.10,.018);
    arm.yz=rot(w*.75)*arm.yz;arm.xy=rot(-.31-.18*cos(time*4.)-.62*look)*arm.xy;
    arm.y+=.161;
    d=U(d,length(arm-vec3(0,clamp(arm.y,-.126,.14),0))-.113,1.);
    d=U(d,length(arm+vec3(0,.17,0))-.14,1.);
    vec3 foot=vec3(b.x-.394,p.y-.138-lift*.162,b.z-.048-.212*w);
    d=U(d,box(foot,vec3(.195,.133,.256),.117),1.);
    d=U(d,length(vec3(foot.x,foot.y-clamp(foot.y,.04,.38),foot.z+.04))-.11,1.);
    d=U(d,box(q-vec3(.433,-.516,.445),vec3(.075,.021,.016),.015),4.);
    return d;
}
vec3 botColor(vec3 p,vec3 rd,float id) {
    vec2 e=vec2(.002,0.);
    vec3 n=normalize(vec3(bot(p+e.xyy).x-bot(p-e.xyy).x,bot(p+e.yxy).x-bot(p-e.yxy).x,bot(p+e.yyx).x-bot(p-e.yyx).x));
    vec3 q=local(p);
    vec3 b=vec3(.59,.008,.009);
    float gloss=1.;
    if(id==2.)b=vec3(.028,.016,.019);
    if(id==3.){b=vec3(.006,.009,.014);gloss=.23;}
    vec3 L=normalize(vec3(-2.5,3.,2.8)-p),R=reflect(rd,n);
    float fres=pow(1.-sat(dot(n,-rd)),3.);
    float ao=sat(.3+.7*bot(p+n*.12).x/.12)*sat(.62+.48*p.y);
    vec3 c=b*(.25+.65*max(0.,dot(L,n))+.23*n.y+.18*max(0.,n.x))*ao;
    c+=vec3(.8,.08,.027)*pow(sat(-n.z*.54+n.y*.79),2.);
    c+=vec3(1.,.42,.15)*(.042+.78*fres)*(.3+.7*sat(n.y))*(.35+.6*ao);
    c+=gloss*(.6*pow(sat(dot(L,R)),29.)+.96*pow(sat(dot(L,R)),185.))*light;
    c+=gloss*.54*light*exp(-sq((abs(R.x)-.72)*18.))*smoothstep(-.35,.04,R.y);
    c+=gloss*vec3(.8,.14,.07)*pow(sat(dot(R,normalize(vec3(2,3,-2)))),18.);
    c+=gloss*.72*light*exp(-sq((R.y-.82)*13.));
    if(id==3.){
        vec2 face=q.xy;
        vec2 eye=vec2(abs(face.x+.053*look)-.238,face.y-.071);
        float blinkH=mix(.121,.016,blink*(hero>.5 && face.x<0.?0.:1.));
        if(hero>1.5){ eye.y-=.033;blinkH*=.66; }
        float eyeD=rect(eye,vec2(.048,blinkH),min(.047,blinkH));
        float grin=length(vec2(face.x,face.y+.058-1.7*sq(face.x))-vec2(clamp(face.x,-.102,.102),0.))-.015;
        if(hero>1.5)grin=length(vec2(face.x,face.y+.118-1.7*sq(face.x))-vec2(clamp(face.x,-.109,.109),0.))-.014;
        float d=min(eyeD,grin);
        if(hero>1.5) {
            vec2 g=vec2(abs(face.x+.028*look)-.242,face.y-.105);
            float rim=abs(rect(g,vec2(.181,.118),.061))-.014;
            float bridge=line(face,vec2(-.066,.09),vec2(.061,.09))-.014;
            float side=line(vec2(abs(face.x),face.y),vec2(.44,.097),vec2(.60,.137))-.015;
            d=min(d,min(side,min(bridge,rim)));
            c+=vec3(.026,.087,.132)*(1.-smoothstep(-.008,.0,rect(g,vec2(.18,.118),.063)));
        }
        float x=face.x;
        float pulse=.027+.26*exp(-sq((x-.05)*23.))-.18*exp(-sq((x-.13)*24.))+.09*exp(-sq((x+.115)*24.));
        float trace=abs(face.y-pulse)*.55-.009;
        d=mix(d,trace,scan);
        c+=vec3(1.,.42,.22)*(.32*exp(-max(d,0.)*29.)+1.75*(1.-smoothstep(-.003,.004,d)))*(.92+.08*sin(q.y*450.));
        c+=vec3(.085,.035,.027)*smoothstep(-.04,.04,face.y+.3*face.x-.25);
        c+=.008*vec3(1.,.6,.4)*sin(face.y*382.);
    }
    if(id==4.)c=vec3(1.2,.26,.08);
    if(id==1.&&q.y<-.485&&q.z>.43&&q.x<-.03&&q.x>-.525){
        float g=rect(vec2(mod(q.x,.049)-.0245,q.y+.516),vec2(.009,.026),.008);
        c*=.12+.88*smoothstep(-.002,.002,g);
    }
    return c;
}
float strip(float x,float w){return 1.-smoothstep(w,w+.003,abs(x));}
vec3 metal(float x,float y,float w){
    return brass*(.11+.28*sq(sin(y*2.5+x*23.))+.06*noise(vec2(y*34.,x*320.))+.45*exp(-sq((x/w-.67)*7.))+.34*exp(-sq((x/w+.91)*14.))+.17*exp(-sq((y-2.3)*2.)));
}
vec3 room(vec3 ro,vec3 rd){
    // Walnut cabin, polished runners and a radiused overhead fixture.
    float z=-1.83;
    float tt=(z-ro.z)/rd.z;
    vec3 p=ro+rd*tt;
    bool side=abs(p.x)>1.27;
    if(side){tt=(1.27*sign(p.x)-ro.x)/rd.x;p=ro+tt*rd;}
    if(p.y>3.28){
        p=ro+rd*((3.28-ro.y)/rd.y);
        float d=length(p.xz-vec2(0,-.9));
        return mix(vec3(.33,.158,.068),metal(d-.74,p.z,.064),strip(d-.74,.064))+light*(1.98*strip(d,.68)+.21*exp(-d*1.4));
    }
    if(p.y<0.){
        vec3 ground=ro-rd*ro.y/rd.y;
        return vec3(.16,.079,.03)*(.40+.13*noise(ground.xz*88.)+.46*smoothstep(0.,.86,length(ground.xz-center.xz)))*(1.-.78*exp(-18.*dot(ground.xz-center.xz-vec2(sign(ground.x)*.39,0.),ground.xz-center.xz-vec2(sign(ground.x)*.39,0.))));
    }
    float x=side?p.z+.92:p.x,y=p.y;
    float g=noise(vec2(x*60.+noise(vec2(x*14.,y*3.))*2.,y*1.8))+.24*noise(vec2(x*340.,y*7.));
    vec3 c=vec3(.244,.079,.019)*(.65+.48*g);
    float k=mod(x+.4,.8)-.4;
    float h=rect(vec2(k,p.y-2.),vec2(.344,.876),.034);
    c=mix(c,metal(h,y,.013),strip(h,.013));
    c*=1.-.72*strip(abs(k)-.4,.007);
    c=mix(c,metal(y-.95,x,.05),strip(y-.95,.05));
    c*=.5+.58*sat(y*.5)+.4*sat(y-2.1);
    if(!side){
        vec2 s=vec2(abs(x)-.79,y-2.24);
        float lamp=rect(s,vec2(.058,.213),.05);
        c+=light*(.63*exp(-length(s)*4.3)+.19*exp(-sq(s.x*4.)));
        if(rect(s,vec2(.093,.274),.018)<0.)c=metal(s.x,y,.093);
        c+=light*(2.4*strip(max(lamp,0.),.003)+.27*exp(-max(0.,lamp)*16.));
    }
    return c;
}
vec3 lobby(vec3 ro,vec3 rd,float dist){
    vec2 uv=(ro+rd*dist).xy;float x=abs(uv.x),y=uv.y;
    float slit=door*1.31;
    float grain=noise(uv*145.);
    float l=length(vec2(x-2.21,y-1.94));
    vec3 c=vec3(0.);
    if(x<1.24 && y<3.18){
        if(x<slit)return room(ro,rd);
        float s=x-slit;
        c=vec3(.22,.006,.008)*(.58+.08*grain+.38*sq(cos(s*5.6))+.07*sin(s*472.)+.2*y/3.);
        c+=vec3(.13,.045,.025)*exp(-sq((s-.46)*4.));
        float frame=rect(vec2(s-.633,y-1.58),vec2(.474,1.422),.01);
        if(strip(frame,.008)+strip(frame-.036,.004)>.4)c=metal(frame,y,.012);
        float diamond=abs(s-.636)+abs(y-1.64)*.57;
        if(strip(diamond-.35,.012)+strip(diamond-.25,.007)+strip(diamond-.13,.006)>.45)c=metal(s,y,.36);
        if(s<.046)c=metal(s-.026,y,.02);
        if(s<.007)c*=.15;
        return c;
    }
    // Fluted bronze lintel, dark green padded walls and brass pilasters.
    float bd=max(x-1.24,y-3.18);
    if(bd<.287){
        c=metal(bd-.14,y,.14);
        if(bd>.052&&bd<.22){
            float v=mod(bd-.051,.042)/.042;
            c*=.12+.56*v;
        }
        if(bd<.016)c*=.1;
        return c;
    }
    c=vec3(.026,.067,.064)*(.5+.46*grain+.08*cos(uv.x*85.));
    if(y<1.02)c*=.41+.24*cos(x*49.);
    if(strip(y-1.02,.021)+strip(y-.96,.009)+strip(y-.15,.018)>.5)c=metal(fract(x),y,1.);
    float a=mod(x-1.57,.65);
    if(a<.016&&y>1.03)c=metal(a-.008,y,.008)*.76;
    if(y>3.49&&x<1.04){
        vec2 P=vec2(uv.x,y-3.51);float r=length(P);
        if(r<.414){c=r>.37?metal(r-.394,P.y,.025):vec3(.014,.009,.004);
            float ang=atan(P.x,P.y);
            if(r>.276&&r<.35&&abs(sin(ang*10.))<.132)c=light*.8;
            if(line(P,vec2(0),rot(.83-1.21*smoothstep(.0,.85,time))*vec2(0,.29))<.012)c=red*1.4;
            if(r<.047)c=brass;
        }
    }
    vec2 sw=vec2(x-1.743,y-1.37);
    if(rect(sw,vec2(.089,.219),.012)<0.){c=metal(sw.x,y,.089);if(abs(length(sw)-.048)<.009)c=light*1.4;}
    vec2 S=vec2(x-2.225,y-2.13);
    float d=rect(S,vec2(.08,.48),.065);
    c+=vec3(.34,.13,.023)*exp(-l*2.9);
    if(rect(S,vec2(.136,.544),.033)<0.)c=metal(S.x,y,.14);
    if(d<0.)c=light*(1.45+.19*sin(S.x*149.));
    c+=light*.19*exp(-max(0.,d)*9.);
    if(x>2.75)c*=.7+.3*sin(x*29.);
    return c*(.55+.45*smoothstep(0.,.55,y));
}
vec3 ray(vec3 ro,vec3 rd, float cutoff){
    float wall=-ro.z/rd.z;float t=max(.0,(center.z+.95-ro.z)/rd.z);
    if(abs(ro.x+t*rd.x)<2.6){
        for(int i=0;i<78;i++){
            if(t>cutoff)break;
            if(t>wall && (abs(ro.x+wall*rd.x)>=door*1.31 || ro.y+wall*rd.y>=3.18))break;
            if(t>wall+2.4)break;
            vec3 p=ro+rd*t;
            vec2 h=bot(p);
            if(h.x<.00072){if(p.y>-.001)return botColor(p,rd,h.y);break;}
            t+=h.x*.86;
        }
    }
    if(wall>cutoff)return vec3(-1.); return lobby(ro,rd,wall);
}
// A separate black-box studio for the end title. Use the very same 3D character.
vec3 displayShot(vec2 p) {
    float y=portrait>.5?.366:.286;
    vec2 uv=(p-vec2(0.,y))*mix(1.10,.82,portrait);
    if(hero>1.5)uv=(p-vec2(0.,portrait>.5?.232:.19))*mix(.694,.60,portrait);
    float spin=(1.-smoothstep(0.,.62,time))*.82-.16*cos(2.*time);
    if(hero>1.5)spin=.104*sin(time*3.4);
    vec3 eye=vec3(sin(spin)*3.6,1.16+.11*sin(time*3.),cos(spin)*3.6);
    vec3 target=vec3(0.,.93,0.);
    vec3 front=normalize(target-eye),rt=normalize(cross(front,vec3(0.,1.,0.))),up=cross(rt,front);
    vec3 dir=normalize(front*(.80-.010*time)+rt*uv.x+up*uv.y);
    vec3 stage=vec3(.0025,.0002,.00035);
    stage+=vec3(.083,.001,.001)*exp(-13.*dot(uv,uv));
    float d=2.05;
    for(int i=0;i<70;i++){
        vec3 hit=eye+dir*d;
        vec2 h=bot(hit);
        if(h.x<.00081){
            vec3 b=botColor(hit,dir,h.y);
            return b+vec3(.013,.0002,.0);
        }
        d+=h.x*.87;if(d>5.2)break;
    }
    return stage;
}
vec3 lens(vec2 xy){
    vec3 ro=vec3(.095*sin(time*.78),mix(1.42,1.01,zoom),5.66-2.16*zoom-.89*closeUp);
    vec3 target=vec3(0,mix(1.948,.95,zoom),travel*.7);
    vec3 fw=normalize(target-ro),rt=normalize(cross(fw,vec3(0,1,0))),up=cross(rt,fw);
    vec3 rd=normalize(fw*(1.20+.14*zoom+.42*closeUp)+rt*xy.x+up*xy.y);
    vec3 col;
    if(rd.y<0.&&-ro.y/rd.y<-ro.z/rd.z){
        vec3 hit=ray(ro,rd,-ro.y/rd.y);
        if(hit.r>=0.)return hit;
        vec3 p=ro-rd*ro.y/rd.y;
        vec2 v=mod(p.xz+vec2(.56,.0),1.12);
        float edge=strip(v.x,.005)+strip(v.y,.005);
        vec3 refl=reflect(rd,vec3(0,1,0));
        float rough=.024*(.3+.7*fract(p.x*4.));
        refl.x+=rough*(noise(p.xz*90.)-.5);refl.y+=rough*(noise(p.zx*170.)-.5);
        vec3 m=ray(p,refl,500.);
        float shadow=sat(length((p.xz-center.xz)*vec2(.79,1.04))-.28);
        col=(m*(.14+.38*pow(1.+rd.y,4.))+vec3(.043,.028,.022)*(.55+.56*noise(p.xz*8.)))*(1.-.61*edge)*(.21+.79*shadow);
        col+=light*.047*door*exp(-sq(p.x*.92));
        if(p.z<.1)col+=brass*.124;
    }else col=ray(ro,rd,500.);
    return col;
}
void main(){
    phase=stepPhase;
    roll=.065*walking*sin(phase)-.195*look;
    center=vec3(.048*walking*sin(phase),.887+.064*walking*abs(cos(phase))+.012*sin(time*4.),-.89+2.22*travel);
    vec2 p=(gl_FragCoord.xy-mix(vec2(960.,540.),vec2(540.,960.),portrait))/1080.;p.y=-p.y;
    if(hero>.5) {
        center=vec3(0.,.90+.052*sin(time*3.68),0.);
        roll=.042*cos(3.1*time)-.155*look;
        vec3 b=vec3(0.);
        for(int i=0;i<4;i++){vec2 a=vec2((i%2),i/2)-.5;b+=.25*displayShot(p+a*.5/1080.);}
        gl_FragColor=vec4(pow(b,vec3(.55)),1.);
        return;
    }
    p*=mix(1.,.76+.48*zoom,portrait);
    vec3 c=vec3(0.);
    for(int i=0;i<4;i++){vec2 a=vec2((i%2),i/2)-.5;c+=.25*lens(p+a*.5/1080.);}
    c=pow(max(c,vec3(0.)),vec3(.52));gl_FragColor=vec4(c,1.);
}
