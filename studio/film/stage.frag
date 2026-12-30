#version 330 compatibility
// Orbital stage. Analytic sphere, finite rings and a moving point field.
// The stereo master drives rim strength, ring spacing and the polar lights.
uniform float time,energy,portrait,progress,red,green,blue,phase;
float sat(float a){return clamp(a,0.,1.);}
float hash(vec2 p){vec3 q=fract(p.xyx*vec3(.1533,.191,.1939));q+=dot(q,q.yzx+19.2);return fract((q.x+q.z)*q.y);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float star(vec2 uv, float z) {
    vec2 p=uv*z;
    vec2 cell=floor(p);
    float n=hash(cell);
    float l=length(fract(p)-.17-.65*vec2(hash(cell+31.),hash(cell-16.)));
    return step(.93,n)*(.05+.55*n)*exp(-l*l*240.)*(.72+.28*sin(3.*time+40.*n));
}
void main(){
    vec2 size=mix(vec2(1920.,1080.),vec2(1080.,1920.),portrait);
    vec2 p=(gl_FragCoord.xy-.5*size)/1080.;
    vec3 key=vec3(red,green,blue);
    vec3 cream=vec3(1.,.876,.719);
    vec3 rgb=vec3(.009,.006,.017);
    vec2 u=p-vec2(.012*sin(time*.52),-.09-.091*portrait);
    float age=progress;
    u*=1.08-.18*age+.035*sin(phase*3.141592);
    float r=length(u);
    float rad=.192+.016*energy+.022*portrait;
    float air=exp(-6.6*abs(r-rad));
    rgb+=key*(.097*air+.04*exp(-4.*r));
    rgb+=cream*(star(p+time*.004,48.)+star(p-time*.0029,105.)*.46);
    vec3 light=normalize(vec3(-.73+.27*sin(.84*time),-.55,-.26));
    vec2 q=u*rot(.246+.126*sin(time*.42));
    float tilt=.295+.19*sin(.488*time);
    vec2 g=q*vec2(1.,1./tilt);
    float orbit=length(g);
    float phi=atan(g.y,g.x);
    if(r<rad){
        vec3 n=vec3(u/rad,sqrt(1.-r*r/(rad*rad)));
        float lat=asin(clamp(n.y,-1.,1.));
        float x=sin(atan(n.z,n.x)*4.+time*.55);
        float bands=.5+.5*sin(119.*lat+3.7*x+sin(33.*lat-time*.65)*1.5);
        float rim=pow(1.-n.z,3.1);
        float diffuse=smoothstep(-.11,.32,dot(n,light));
        rgb=vec3(.026,.009,.027)+key*(.024+diffuse*(.47+.22*bands)+rim*.715);
        rgb+=cream*(.46*rim+.27*pow(max(0.,dot(n,light)),8.));
    }
    if(q.y>0. || r>rad){
        float ring=exp(-abs(orbit-.329)*77.);
        float radial=.26+.74*pow(.5+.5*sin(1301.*orbit+sin(13.*phi+time)),2.);
        float tr=exp(-abs(orbit-.336)*27.)*smoothstep(.263,.287,orbit);
        rgb+=key*(ring*.86+tr*radial*(.46+energy));
        rgb+=cream*(.95*exp(-abs(orbit-.33)*670.)+.4*exp(-abs(orbit-.274)*760.));
        for(int i=0;i<6;i++){
            float b=float(i);
            float a=time*(.63+.093*b)+2.38*b;
            vec2 satPos=(.265+b*.026)*vec2(cos(a),sin(a));
            vec2 delta=(g-satPos)*vec2(1.,tilt);
            rgb+=(key+cream*.37)*(.69+energy)*exp(-length(delta)*(105.+b*15.));
        }
    }
    rgb+=key*exp(-abs(r-rad)*119.)*(.235+.56*energy);
    rgb+=cream*exp(-abs(r-rad)*799.)*sat(1.-2.5*u.x);
    float flare=abs(u.y+.106+.053*u.x);
    rgb+=key*.16*exp(-177.*flare)*exp(-7.*abs(u.x+.19));
    gl_FragColor=vec4(rgb,1.);
}
