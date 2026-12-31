#version 330 compatibility
// A rotating metal ring, with a softbox, a horizon and a vermilion strip light.
uniform float time,energy,mode,portrait,beat,which;
const float tau=6.2831853;
const vec3 ink=vec3(.029,.024,.042), red=vec3(1.,.249,.062), cream=vec3(1.,.943,.821), blue=vec3(.628,.572,1.);
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sdf(vec3 p){
  float a=atan(p.y,p.x);
  float q=sin(3.*a-1.9*time);
  p.z+=.082*q;
  return length(vec2(length(p.xy)-.685-.032*q,p.z))-(.163+.029*cos(4.*a+time*1.4)+.025*energy);
}
vec3 ring(vec2 xy,vec3 back){
    if(dot(xy,xy)>1.04)return back;
    vec3 origin=vec3(xy,1.5), dir=vec3(0.,0.,-1.);
    float tilt=.20+.73*sin(.815*time+.25);
    mat2 r=rot(tilt), z=rot(-time*.36-.6);
    origin.xy=z*origin.xy;
    origin.yz=r*origin.yz;dir.yz=r*dir.yz;
    float d=.32;
    vec3 p;
    for(int i=0;i<38;i++){
        p=origin+d*dir;
        float f=sdf(p);
        d+=.91*f;
        if(f<.0007 || d>2.68) break;
    }
    if(d>2.68 || sdf(p)>.003)return back;
    vec2 e=vec2(.001,0.);
    vec3 n=normalize(vec3(sdf(p+e.xyy)-sdf(p-e.xyy),sdf(p+e.yxy)-sdf(p-e.yxy),sdf(p+e.yyx)-sdf(p-e.yyx)));
    vec3 v=reflect(dir,n);
    v.yz=transpose(r)*v.yz; v.xy=transpose(z)*v.xy;
    float b=v.y+.32*v.x+.23*sin(2.1*v.z+time*.91);
    float rim=pow(1.-abs(dot(n,dir)),3.);
    vec3 c=mix(ink,blue,.57+.44*sin(5.8*b+2.1*v.z));
    c=mix(c,vec3(.063,.019,.052),smoothstep(-.235,-.22,b));
    c=mix(c,mix(red,vec3(.23,.041,.041),smoothstep(.19,.66,b)),smoothstep(.085,.101,b));
    c=mix(c,cream,.88*smoothstep(.68,.91,b));
    c+=vec3(1.,.98,1.)*(.71*exp(-40.*abs(b+.44))+.89*exp(-33.*abs(b-.116))+.63*exp(-13.*abs(v.x-.61)));
    c+=vec3(.87,.9,1.)*smoothstep(.59,.64,-v.x)*smoothstep(.5,.56,v.z);
    c=mix(c,vec3(.029,.021,.067),.88*(1.-smoothstep(.009,.028,abs(v.x+.49))));
    c+=.77*rim*vec3(.85,.83,1.);
    return c*(.72+.28*smoothstep(.47,.70,length(p.xy)));
}
void main(){
    vec2 uv=gl_TexCoord[0].xy;
    vec2 ratio=portrait>.5 ? vec2(1.,1.777778):vec2(1.777778,1.);
    vec2 p=2.*(uv-.5)*ratio;
    int m=int(mode+.5);
    vec3 col=ink;
    float t=time;
    float pump=exp(-fract(beat)*5.);
    if(m==0 || m==1 || m==2 || m==3){
        col=m==0?ink:m==1?red:m==2?blue:cream;
        float wave=length(p-vec2(cos(t),sin(t))*.58);
        col*=.976+.015*sin(2.3*wave+t);
    }else if(m==4 || m==5 || m==6){
        float r=length(p),a=atan(p.y,p.x);
        float f=.54+.46*sin(t*.73);
        vec3 sky=m==4?vec3(.39,.23,1.):m==5?red:vec3(.16,.083,.38);
        col=mix(ink,sky,.46*exp(-1.95*abs(r-.57))*(.64+.36*cos(a*2.+t))+.073);
        col=mix(col,vec3(.062,.028,.154),.26*smoothstep(.0,1.17,r));
        if(m==4 || m==5) {
            vec2 q=p;
            if(m==5)q+=portrait>.5?vec2(0.,-.55):vec2(-.6,0.);
            col=ring(q/(m==4?1.11+.058*pump:1.22+.052*pump),col);
        }else {
            vec2 q=(rot(t*.23)*p);
            float ang=atan(q.y,q.x);
            float k=log(max(.01,r))+.13*sin(3.*ang+t*.83)-.22*t;
            float spiral=sin(k*27.+3.*ang);
            col=mix(col,mix(blue,red,.52+.48*cos(ang*2.-t)),smoothstep(.58,.81,spiral)*smoothstep(.37,1.7,r)*.62);
        }
    }else if(m==7){
        float rad=length(p);
        float a=atan(p.y,p.x)+time*.21;
        float rings=smoothstep(.68,.91,cos(297.*rad+.6*cos(3.*a+time)));
        col=vec3(.084,.067,.112)+rings*.056;
        col+=vec3(.61,.52,.95)*pow(abs(cos(2.*a+.17*sin(rad*18.+time))),13.)*.28;
        col*=.83+.11*sin(rad*63.+1.3);
        col=mix(ink,col,1.-smoothstep(.934,.94,rad));
        col=mix(col,which>.5?blue:red,1.-smoothstep(.37,.375,rad));
        col=mix(col,ink,1.-smoothstep(.029,.032,rad));
    }else {
        vec2 u=p;
        float h=.07*sin(t*.86)+.1;
        float x=length(u-vec2(.44*cos(.86*t),h));
        float y=length(u-vec2(-.62*cos(.54*t),-.38));
        col=mix(ink,m==8?blue:red,exp(-1.34*x*x));
        col=mix(col,m==8?red:blue,exp(-2.43*y*y));
        col+=cream*.31*exp(-11.*x*x);
        float bands=.5+.5*cos(length(u+vec2(.42*sin(time),.18))*154.-3.*t);
        col*=.90+.10*bands;
    }
    gl_FragColor=vec4(col,1.);
}
