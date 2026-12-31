#version 330 compatibility
uniform sampler2D frame;
uniform float time,level,halation,water,swipe,optic,fringe,flare,bpm;
float hash(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){
    vec2 uv=gl_TexCoord[0].xy;
    vec2 xy=uv-.5;
    vec2 pos=uv;
    float beat=time*bpm/60.;
    if(water>.01) {
        float d=sin(uv.y*7.8+time*3.1+sin(uv.x*3.6+time));
        pos+=vec2(.031*d,.024*sin(uv.x*7.1+time*3.52))*water;
    }
    if(swipe>.001){
        float j=floor(pos.y*18.);
        pos.x+=swipe*(.10+.25*hash(vec2(j,.4)))*sin(j*4.6+time);
        pos.x=fract(pos.x);
    }
    float spread=.00039+.0019*optic+.0025*swipe;
    vec3 c=textureLod(frame,pos,0.).rgb;
    c.r=textureLod(frame,pos+xy*spread,0.).r;
    c.b=textureLod(frame,pos-xy*spread,0.).b;
    vec3 glow=textureLod(frame,pos,3.8).rgb+textureLod(frame,pos,5.7).rgb;
    c+=glow*halation*(1.-c);
    c*=1.0-.165*dot(xy,xy);
    float gr=hash(gl_FragCoord.xy+fract(floor(time*24.)*.913)*311.);
    c+=(gr-.5)*.031;
    c+=.0018*sin(gl_FragCoord.y*3.14);
    gl_FragColor=vec4(max(c*level,vec3(.009,.007,.016)),1.);
}
