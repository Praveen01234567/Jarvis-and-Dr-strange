#!/usr/bin/env python3
from pathlib import Path

path = Path("kannada_vision_ai.html")
if not path.exists():
    raise SystemExit("Run this script from the repository root; kannada_vision_ai.html was not found.")
source = path.read_text(encoding="utf-8")
if "Select printed-text area" in source and "Engine confidence:" in source:
    raise SystemExit("Patch appears to be already applied.")

style_old = "video,img.preview{display:block;width:100%;"
style_new = ".cropCanvas{display:block;width:100%;height:auto;max-height:65vh;object-fit:contain;background:#111827;border-radius:12px;margin-top:9px;touch-action:none;border:2px solid #94a3b8}.cropHelp{font-size:12px;color:#526078;margin-top:6px}video,img.preview{display:block;width:100%;"
if source.count(style_old) != 1:
    raise SystemExit("CSS anchor mismatch; no changes made.")
source = source.replace(style_old, style_new, 1)

replacements = [
(
'''<img id="preview" class="preview hidden" alt="Selected page preview"><div class="actions">''',
'''<img id="preview" class="preview hidden" alt="Selected page preview"><div class="actions"><button id="cropMode" class="alt" disabled>Select printed-text area</button><button id="resetCrop" class="alt" disabled>Clear selection</button><button id="readCrop" disabled>Read selected area</button></div><canvas id="cropCanvas" class="cropCanvas hidden" aria-label="Image crop selector"></canvas><div id="cropHelp" class="cropHelp hidden">Drag over the bold printed Kannada text. Avoid dotted tracing, page borders and pictures. If no area is selected, use full-page OCR.</div><div class="actions">'''
),
(
'''let worker=null,selected=null,stream=null,rec=null,confirmedText='',sourceImage='',lastResult='';''',
'''let worker=null,selected=null,stream=null,rec=null,confirmedText='',sourceImage='',lastResult='',cropImage=null,cropRect=null,cropDragging=false,cropStart=null;'''
),
(
'''async function ocr(image){let w=image.width||image.naturalWidth,h=image.height||image.naturalHeight;if(!w||!h)throw Error('Image dimensions unavailable');let c=document.createElement('canvas'),scale=Math.min(2,2200/Math.max(w,h));c.width=Math.round(w*scale);c.height=Math.round(h*scale);c.getContext('2d').drawImage(image,0,0,c.width,c.height);let wk=await getWorker(),r=await wk.recognize(c);return (r.data.text||'').trim();}
async function runOCR(image){try{let t=await ocr(image);$('source').value=t;invalidate();$('confirm').disabled=!words().length;status('ocrStatus',t?'OCR finished. Compare the text with the photo and correct it.':'No Kannada text detected. Try a clearer photo.','ok');}catch(e){status('ocrStatus','OCR failed: '+e.message,'error');}}''',
'''async function ocr(image){let w=image.width||image.naturalWidth,h=image.height||image.naturalHeight;if(!w||!h)throw Error('Image dimensions unavailable');let c=document.createElement('canvas'),scale=Math.min(2,2600/Math.max(w,h));c.width=Math.max(1,Math.round(w*scale));c.height=Math.max(1,Math.round(h*scale));let x=c.getContext('2d',{willReadFrequently:true});x.drawImage(image,0,0,c.width,c.height);let im=x.getImageData(0,0,c.width,c.height),d=im.data;for(let i=0;i<d.length;i+=4){let g=.299*d[i]+.587*d[i+1]+.114*d[i+2];g=Math.max(0,Math.min(255,(g-128)*1.22+128));d[i]=d[i+1]=d[i+2]=g;}x.putImageData(im,0,0);let wk=await getWorker(),r=await wk.recognize(c);return {text:(r.data.text||'').trim(),confidence:Number.isFinite(r.data.confidence)?Math.round(r.data.confidence):null};}
async function runOCR(image){try{let r=await ocr(image),t=r.text;$('source').value=t;invalidate();$('confirm').disabled=!words().length;let score=r.confidence===null?'not reported':r.confidence+'/100 (engine confidence, not accuracy)';status('ocrStatus',(t?'OCR finished. Engine confidence: '+score+'. Compare every character with the original photo.':'No Kannada text detected. Try a clearer photo or select a tighter crop.')+' OCR output is unverified until you check it.','ok');}catch(e){status('ocrStatus','OCR failed: '+e.message,'error');}}'''
),
(
'''$('photo').onchange=e=>{selected=e.target.files?.[0];if(!selected)return;let u=URL.createObjectURL(selected);$('preview').src=u;$('preview').classList.remove('hidden');$('preview').onload=()=>URL.revokeObjectURL(u);invalidate();status('ocrStatus','Photo selected. Tap Read selected photo.','ok');};''',
'''function drawCrop(){let c=$('cropCanvas'),ctx=c.getContext('2d');if(!cropImage)return;ctx.clearRect(0,0,c.width,c.height);ctx.drawImage(cropImage,0,0,c.width,c.height);if(cropRect){ctx.save();ctx.strokeStyle='#f59e0b';ctx.lineWidth=Math.max(4,c.width/500);ctx.setLineDash([12,8]);ctx.strokeRect(cropRect.x,cropRect.y,cropRect.w,cropRect.h);ctx.fillStyle='rgba(245,158,11,.12)';ctx.fillRect(cropRect.x,cropRect.y,cropRect.w,cropRect.h);ctx.restore();$('readCrop').disabled=cropRect.w<12||cropRect.h<12;}else $('readCrop').disabled=true;}
function cropPoint(e){let r=$('cropCanvas').getBoundingClientRect(),c=$('cropCanvas');return{x:Math.max(0,Math.min(c.width,(e.clientX-r.left)*c.width/r.width)),y:Math.max(0,Math.min(c.height,(e.clientY-r.top)*c.height/r.height))};}
$('cropCanvas').addEventListener('pointerdown',e=>{if(!cropImage)return;e.preventDefault();$('cropCanvas').setPointerCapture(e.pointerId);cropDragging=true;cropStart=cropPoint(e);cropRect={x:cropStart.x,y:cropStart.y,w:0,h:0};drawCrop();});
$('cropCanvas').addEventListener('pointermove',e=>{if(!cropDragging)return;let p=cropPoint(e);cropRect={x:Math.min(cropStart.x,p.x),y:Math.min(cropStart.y,p.y),w:Math.abs(p.x-cropStart.x),h:Math.abs(p.y-cropStart.y)};drawCrop();});
function endCrop(){cropDragging=false;if(cropRect&&(cropRect.w<12||cropRect.h<12))cropRect=null;drawCrop();}
$('cropCanvas').addEventListener('pointerup',endCrop);$('cropCanvas').addEventListener('pointercancel',endCrop);
$('cropMode').onclick=async()=>{if(!selected)return;try{cropImage=await decode(selected);let w=cropImage.width||cropImage.naturalWidth,h=cropImage.height||cropImage.naturalHeight,scale=Math.min(1,1800/Math.max(w,h)),c=$('cropCanvas');c.width=Math.round(w*scale);c.height=Math.round(h*scale);cropRect=null;c.classList.remove('hidden');$('cropHelp').classList.remove('hidden');$('resetCrop').disabled=false;drawCrop();status('ocrStatus','Drag on the image to select only the bold printed Kannada text.','ok');}catch(e){status('ocrStatus','Could not open image for cropping: '+e.message,'error');}};
$('resetCrop').onclick=()=>{cropRect=null;drawCrop();status('ocrStatus','Selection cleared. Draw a new crop or use full-page OCR.');};
$('readCrop').onclick=async()=>{if(!cropImage||!cropRect)return;let c=document.createElement('canvas'),r=cropRect;c.width=Math.round(r.w);c.height=Math.round(r.h);c.getContext('2d').drawImage(cropImage,r.x,r.y,r.w,r.h,0,0,c.width,c.height);$('readCrop').disabled=true;await runOCR(c);$('readCrop').disabled=false;};
$('photo').onchange=e=>{selected=e.target.files?.[0];if(!selected)return;let u=URL.createObjectURL(selected);$('preview').src=u;$('preview').classList.remove('hidden');$('preview').onload=()=>URL.revokeObjectURL(u);$('cropMode').disabled=false;$('resetCrop').disabled=true;$('cropCanvas').classList.add('hidden');$('cropHelp').classList.add('hidden');cropImage=null;cropRect=null;invalidate();status('ocrStatus','Photo selected. Use full-page OCR or select a crop around bold printed text.','ok');};'''
)
]
for old, new in replacements:
    if source.count(old) != 1:
        raise SystemExit("Patch anchor mismatch; no changes made.")
    source = source.replace(old, new, 1)

path.write_text(source, encoding="utf-8")
print("Patched kannada_vision_ai.html")
print("Crop selection, contrast preprocessing and confidence display added.")
print("Manual verification remains mandatory.")
