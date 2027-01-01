/* Build/render deterministic real 3D motion clip using pinned Three.js / esbuild / Chromium.
   Usage: node render_litho.mjs /absolute/path/Vazirmatn.ttf [--preview]
   Original clip, no internet or audiovisual source content included. */
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath,pathToFileURL} from 'node:url';import {spawn} from 'node:child_process';import {build} from 'esbuild';import chromiumBin from '@sparticuz/chromium';import {chromium} from 'playwright-core';
const D=path.dirname(fileURLToPath(import.meta.url)),FONT=process.argv[2],film=process.argv[3]||'dynamics',preview=process.argv.includes('--preview');
const bundle=await build({entryPoints:[path.join(D,'mems-motion.js')],bundle:true,write:false,format:'iife',minify:true});
const font=fs.readFileSync(FONT).toString('base64');
const html=`<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><style>
@font-face{font-family:Vazir;src:url(data:font/ttf;base64,${font});font-weight:100 900}
*{box-sizing:border-box}html,body{width:1280px;height:720px;margin:0;overflow:hidden;font-family:Vazir,sans-serif;background:#edf4f1;color:#182c43}body{background:radial-gradient(ellipse at 10% 100%,#dbeee7,transparent 70%),linear-gradient(120deg,#fdfbf6,#f2ece8)}
header{height:165px;padding:24px 38px 0;border-bottom:2px solid #c7d8df;margin:0 38px;padding-inline:0}
.top{display:flex;justify-content:space-between;align-items:center}.brand{direction:ltr;font:bold 17px Arial;color:#fff;background:var(--accent);padding:12px 19px;border-radius:25px;letter-spacing:.9px}.top span{font:650 19px Vazir;color:var(--accent)}
#title{font:820 39px/1.28 Vazir;margin:14px 0 3px;text-align:right}#sub{font:500 20px/1.5 Vazir;color:#516774}
.stage{position:absolute;left:38px;top:178px;width:806px;height:445px;border-radius:18px;overflow:hidden;border:2px solid #becde1;background:#e8f1ef;display:flex;justify-content:center;align-items:center}
#stage3d{position:absolute;left:0;top:0;width:806px;height:445px}#stage3d canvas{display:block;width:806px;height:445px}#annotations{position:absolute;left:0;top:0;width:806px;height:445px;pointer-events:none;font-family:Vazir}#graph{position:absolute;left:0;top:0;width:806px;height:445px;visibility:hidden}#graph svg{width:100%;height:100%;font-family:Vazir,Arial,sans-serif}
.side{position:absolute;right:38px;top:178px;width:380px;height:445px;border-radius:18px;background:#ffffffd9;border:1.5px solid #c9cce4;padding:18px 25px;display:flex;flex-direction:column;justify-content:center}
#phase{font:650 16px/1.5 Vazir;color:var(--accent);text-align:right;margin-bottom:4px}
#en{font:700 19px/1.2 Arial;color:#53707f;text-align:right;direction:ltr;letter-spacing:.8px;margin-bottom:14px}
#copy p{font:540 21px/1.65 Vazir;line-height:1.57;margin:0 0 12px;text-align:right;border-right:3px solid var(--accent);padding:0 12px 0 0}
#formula{font:700 20px/1.3 Arial;direction:ltr;text-align:center;color:#725b97;background:#eee9fa;border-radius:8px;padding:7px 5px;margin:3px 0 9px}#formula[hidden]{display:none}#take{font:730 19px/1.55 Vazir;color:var(--accent);margin-top:3px;border-top:1px solid #cfdae2;padding-top:10px;text-align:right}
footer{position:absolute;left:38px;right:38px;bottom:18px;color:#536d79}
#ticks{display:flex;direction:ltr;gap:8px;height:42px;margin-bottom:7px}.tick{flex:1;position:relative;height:7px;background:#d3ddec;border-radius:5px}.tick i{position:absolute;inset:0 auto 0 0;border-radius:5px}.tick small{position:absolute;top:11px;left:0;right:0;text-align:center;font:650 16px Vazir;color:#35536a;white-space:nowrap}
#clock{direction:ltr;font:600 15px Arial;float:left}#ref{font:500 15px Arial;direction:ltr;float:right}
</style>
<header><div class="top"><span>از سازه تا سیگنال</span><div class="brand">FAB ATLAS / 04 · MOTION STUDY</div></div><h1 id="title"></h1><div id="sub"></div></header>
<div class="stage"><div id="stage3d"></div><svg id="annotations" viewBox="0 0 806 445"></svg><div id="graph"></div></div>
<aside class="side"><div id="phase"></div><div id="en"></div><div id="copy"></div><div id="formula" hidden>C<sub>s</sub>/C<sub>0</sub> = k(1−f)<sup>k−1</sup></div><div id="take"></div></aside>
<footer><div id="ticks"></div><span id="clock"></span><span id="ref">MIT OCW · Analog Devices | Original 3D model · assumed values</span></footer><script>${bundle.outputFiles[0].text}</script></html>`;
const htmlPath=path.join(D,'mems-'+film+'.html');fs.writeFileSync(htmlPath,html);
const b=await chromium.launch({executablePath:await chromiumBin.executablePath(),headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1,offline:true});let errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(pathToFileURL(htmlPath).href+'?film='+film);await p.waitForFunction(()=>typeof window.renderAt==='function');await p.evaluate(()=>document.fonts.ready);
if(preview){for(let [i,t] of (film==='dynamics'?[2.8,6,9.5,16,21,27,33,38]:[2.5,7,10.5,18,24,29.5,34,38.5]).entries()){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:path.join(D,film+'-preview-'+(i+1)+'.jpg'),type:'jpeg',quality:94});}console.log('preview errors',errors);await b.close();process.exit(errors.length?1:0)}
const fps=24,duration=40,out=path.join(D,film==='dynamics'?'mems-dynamics.webm':'mems-capacitance.webm');
const ff=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','-','-an','-c:v','libvpx-vp9','-crf','27','-b:v','0','-deadline','good','-cpu-used','4','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
let ready=true;ff.stdin.on('error',e=>{ready=false;console.error(e)});
for(let i=0;i<fps*duration;i++){if(!ready)throw Error('encoder failed');await p.evaluate(t=>renderAt(t),i/fps);const data=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(data))await new Promise(r=>ff.stdin.once('drain',r));if(i%72===0)console.log('frame',i,'/',fps*duration,Date.now());}
ff.stdin.end();await new Promise((r,j)=>ff.on('exit',n=>n===0?r():j(Error('ffmpeg exit '+n))));await b.close();console.log(JSON.stringify({out,bytes:fs.statSync(out).size,frames:fps*duration,errors}));if(errors.length)process.exitCode=1;
