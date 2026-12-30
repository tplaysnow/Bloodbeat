#version 330 compatibility
uniform sampler2D frame;
uniform float time,halation,water,flare,level,swipe,optic,fringe;
float hash(vec2 p){vec3 f=fract(p.xyx*vec3(.1031,.103,.0973));f+=dot(f,f.yzx+33.33);return fract((f.x+f.y)*f.z);}
vec3 blur(vec2 uv,float lod){
    vec2 d=(1./vec2(textureSize(frame,0)))*exp2(lod)*.54;
    return .25*(textureLod(frame,uv+d,lod).rgb+textureLod(frame,uv-d,lod).rgb+textureLod(frame,uv+vec2(d.x,-d.y),lod).rgb+textureLod(frame,uv+vec2(-d.x,d.y),lod).rgb);
}
void main(){
    vec2 uv=gl_TexCoord[0].xy;
    vec2 p=2.*uv-1.;
    float t=time;
    float v=dot(p,p);
    uv+=p*(.0018*optic*v);
    if(time>=55.0 && time<70.) {
        float elapsed=mod(time,5.);
        uv-=p*.0024*elapsed;
    }
    float beat=fract(time*1.6);
    float accent=exp(-beat*6.0)*smoothstep(0.,.065,beat);
    if(water>0.)uv-=p*accent*.0017;
    float slip=swipe*swipe;
    if(swipe>.001){
       uv-=p*.044*slip;
       uv.x+=slip*.008*(1.+sin(uv.y*5.7));
    }
    float r=water>0.?max(uv.y-water,0.):0.;
    if(r>0.){
        float n=hash(vec2(floor(uv.y*740.),floor(t*15.)));
        uv.y=water-r*.91+.004*cos(uv.x*26.+r*173.-t*2.6)+n*.005;
        uv.x+= (.08*r+.0014)*(sin(232.*r-t*3.1)+.54*cos(483.*r-t*2.15)+.46*sin(912.*r+t*6.2)+.41*cos(91.*r+t*4.+uv.x*13.)+n*.29);
    }
    vec3 core=textureLod(frame,uv,.14+min(2.65,r*22.)).rgb;
    float spread=fringe*(.00016+.00042*v)+.0042*slip;
    core.r=textureLod(frame,uv+p*spread,.16+min(2.65,r*22.)).r;
    core.b=textureLod(frame,uv-p*spread,.16+min(2.65,r*22.)).b;
    if(swipe>.001){
        for(int i=1;i<9;i++)core+=textureLod(frame,uv+vec2(swipe*.004*float(i),0.),.5).rgb;
        core/=9.;
    }
    vec3 bloom=blur(uv,2.)*.22+blur(uv,3.7)*.41+blur(uv,5.5)*.54+blur(uv,6.5)*.35;
    vec3 c=core*.981+halation*bloom*(1.-.77*core);
    if(r>0.){
        float f=exp(-r*9.5);
        c*=.74*f;
        c+=textureLod(frame,gl_TexCoord[0].xy,0.).rgb;
        c+=vec3(.3,.01,.015)*exp(-r*53.);
    }
    c*=1.-(.063+.063*optic)*v;
    float grain=hash(gl_FragCoord.xy+fract(t*.938)*211.);
    c+=.019*(grain-.5);
    c*=.993+.007*cos(gl_FragCoord.y*3.14159);
    if(swipe>.001)c+=vec3(.092,.017,.008)*slip*(.65+.35*cos(4.*uv.y));
    if(water>0.){
        float shine=exp(-abs(uv.x-.33*mod(time,5.)+.30-.11*p.y)*16.);
        c+=.112*shine*vec3(1.,.76,.48)*smoothstep(.23,.75,core.r);
    }
    c+=flare*vec3(1.,.46,.36);
    gl_FragColor=vec4(max(c*level,vec3(.005,.002,.004)),1.);
}
