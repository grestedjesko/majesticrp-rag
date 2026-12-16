import React, { useEffect, useRef, useState } from 'react';

const VERT = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';

const FRAG = `
precision mediump float;
uniform vec2 r;
uniform float t;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void main(){
  vec2 uv=gl_FragCoord.xy/r;
  vec2 p=uv*2.-1.;
  float w=.5+.25*(sin(p.x*1.1+t*.7)*cos(p.y*.8+t*.5)+sin(p.x*1.6-t*.45)*cos(p.y*1.3-t*.65));
  float spot=(1.-smoothstep(.45,.9,length(uv-.5)))*(.72+.28*sin(p.x*1.4+t*.27)*cos(p.y*1.6-t*.38));
  float v=w*spot;
  PALETTE
  vec3 col=v<.5?mix(c0,c1,v*2.):mix(c1,c2,v*2.-1.);
  float a=v*.4*(1.-smoothstep(.3,1.,length(p)));
  a=max(a+(h(gl_FragCoord.xy+fract(t))-.5)/255.,0.);
  gl_FragColor=vec4(col*a,a);
}`;

const RENDER_SCALE = 0.5;

// Шейдер PIKME с палитрой Majestic.
const PALETTE = 'vec3 c0=vec3(.34,.02,.16),c1=vec3(.93,.14,.37),c2=vec3(.40,.02,.24);';

export const HeroGlow: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [fallback, setFallback] = useState(false);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    if (window.matchMedia('(max-width: 700px), (prefers-reduced-motion: reduce)').matches) {
      setFallback(true);
      return;
    }
    const gl = canvas.getContext('webgl', { premultipliedAlpha: true, antialias: false });
    if (!gl) { setFallback(true); return; }

    const shader = (type: number, src: string) => {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, src);
      gl.compileShader(s);
      return s;
    };
    const prog = gl.createProgram()!;
    gl.attachShader(prog, shader(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FRAG.replace('PALETTE', PALETTE)));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { setFallback(true); return; }
    gl.useProgram(prog);

    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const uR = gl.getUniformLocation(prog, 'r');
    const uT = gl.getUniformLocation(prog, 't');

    const start = performance.now();
    let raf = 0;
    let visible = true;

    const draw = (now: number) => {
      gl.uniform1f(uT, (now - start) / 1000 + 12);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      canvas.classList.add('is-ready');
    };
    const loop = (now: number) => { draw(now); raf = requestAnimationFrame(loop); };
    const play = () => {
      cancelAnimationFrame(raf);
      if (visible && !document.hidden) raf = requestAnimationFrame(loop);
    };
    const resize = () => {
      canvas.width = Math.max(1, Math.round(canvas.clientWidth * RENDER_SCALE));
      canvas.height = Math.max(1, Math.round(canvas.clientHeight * RENDER_SCALE));
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform2f(uR, canvas.width, canvas.height);
      draw(performance.now());
      play();
    };

    const ro = new ResizeObserver(resize);
    ro.observe(canvas);
    resize();
    const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; play(); });
    io.observe(canvas);
    document.addEventListener('visibilitychange', play);

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      io.disconnect();
      document.removeEventListener('visibilitychange', play);
      gl.deleteProgram(prog);
      gl.getExtension('WEBGL_lose_context')?.loseContext();
    };
  }, []);

  if (fallback) return <div aria-hidden className="home-hero-glow" />;
  return <canvas ref={ref} aria-hidden className="home-hero-glow-canvas" />;
};
