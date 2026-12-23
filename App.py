
from flask import Flask, request, jsonify, Response
from google import genai
from google.genai import types
import base64
import json

app = Flask(__name__)

# ==========================================
# ASK GEMINI API KEY IN COMMAND PROMPT
# ==========================================

print("\n================================")
print("       GESTURE 3D STUDIO")
print("================================")

API_KEY = input("Enter Gemini API Key: ").strip()

if not API_KEY:
    print("ERROR: API key is required.")
    raise SystemExit

try:
    client = genai.Client(api_key=API_KEY)
    client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Say Connected"
    )
    print("Gemini API connected successfully!")

except Exception as e:
    print("Gemini API error:", e)
    raise SystemExit


# ==========================================
# ONE PAGE HTML + CSS + JAVASCRIPT
# ==========================================

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<title>Gesture 3D Studio</title>
<meta name="viewport" content="width=device-width,initial-scale=1">

<style>
*{box-sizing:border-box}
body{
 margin:0;background:#111318;color:white;
 font-family:Arial;padding:20px
}
header{
 padding:18px;background:#202127;
 border:1px solid #444;border-radius:12px;
 margin-bottom:18px
}
h1{color:#d9b66f;margin:0}
.main{
 display:grid;grid-template-columns:1fr 1fr;
 gap:18px
}
.panel{
 background:#202127;padding:18px;
 border-radius:12px;border:1px solid #444
}
video,canvas,#three{
 width:100%;border-radius:8px;
 background:#fff
}
video{background:#000}
canvas{height:auto;touch-action:none}
#three{height:350px;background:#17191e}
button{
 background:#d9b66f;color:#111;
 border:0;padding:11px;margin:5px;
 border-radius:6px;cursor:pointer;
 font-weight:bold
}
input{margin:8px}
#result{white-space:pre-wrap;color:#e5c987}
@media(max-width:750px){
 .main{grid-template-columns:1fr}
}
</style>
</head>

<body>

<header>
<h1>GESTURE 3D STUDIO</h1>
<p>Hand Gesture Drawing to 3D Object Creation</p>
<p>Gemini AI Connected</p>
</header>

<div class="main">

<div class="panel">
<h2>Hand Tracking</h2>

<video id="video" autoplay playsinline></video>
<br>
<button onclick="startCamera()">START CAMERA</button>
<button onclick="stopCamera()">STOP CAMERA</button>

<p id="status">Camera not started</p>

<h2>Drawing Canvas</h2>
<canvas id="canvas" width="600" height="450"></canvas>

<br>
<button onclick="clearCanvas()">CLEAR</button>
<button onclick="undo()">UNDO</button>
<button onclick="analyze()">ANALYZE WITH GEMINI</button>

<br>
<label>Brush:</label>
<input type="color" id="color" value="#222222">
<input type="range" id="size" min="1" max="20" value="5">

</div>

<div class="panel">
<h2>3D Object Preview</h2>
<div id="three"></div>
<button onclick="make3D()">GENERATE 3D</button>
<button onclick="reset3D()">RESET VIEW</button>
<div id="result">Draw an object and click Analyze.</div>
</div>

</div>

<script src="https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@mediapipe/camera_utils/camera_utils.js"></script>

<script type="module">
import * as THREE from
'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';

import {OrbitControls} from
'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js';

const box=document.getElementById("three");
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x17191e);

const camera=new THREE.PerspectiveCamera(
45,box.clientWidth/350,0.1,100
);
camera.position.set(5,5,7);

const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(box.clientWidth,350);
box.appendChild(renderer.domElement);

const controls=new OrbitControls(camera,renderer.domElement);
controls.enableDamping=true;

scene.add(new THREE.HemisphereLight(0xffffff,0x555555,2));

const light=new THREE.DirectionalLight(0xffffff,3);
light.position.set(5,8,5);
scene.add(light);

const floor=new THREE.Mesh(
new THREE.PlaneGeometry(20,20),
new THREE.MeshStandardMaterial({color:0x333333})
);
floor.rotation.x=-Math.PI/2;
floor.position.y=-0.1;
scene.add(floor);

let object=new THREE.Group();
scene.add(object);

function animate(){
 requestAnimationFrame(animate);
 controls.update();
 renderer.render(scene,camera);
}
animate();

window.build3D=function(category,color){
 scene.remove(object);
 object=new THREE.Group();
 scene.add(object);

 const mat=new THREE.MeshStandardMaterial({
  color:color||"#d9b66f"
 });

 function cube(x,y,z,w,h,d,m=mat){
  const mesh=new THREE.Mesh(
   new THREE.BoxGeometry(w,h,d),m
  );
  mesh.position.set(x,y,z);
  object.add(mesh);
 }

 if(category==="house"){
  cube(0,1,0,3,2,3);
  const roof=new THREE.Mesh(
   new THREE.ConeGeometry(2.2,1.5,4),
   new THREE.MeshStandardMaterial({color:"#8b493b"})
  );
  roof.position.y=2.8;
  roof.rotation.y=Math.PI/4;
  object.add(roof);
  cube(0,0.5,1.52,0.7,1,0.1,
   new THREE.MeshStandardMaterial({color:"#654321"}));
 }
 else if(category==="car"){
  cube(0,0.6,0,3.5,0.8,1.7);
  cube(0,1.2,0,2,0.6,1.3,
   new THREE.MeshStandardMaterial({color:"#77aacc"}));
  for(const x of [-1.1,1.1]){
   for(const z of [-0.9,0.9]){
    const wheel=new THREE.Mesh(
     new THREE.CylinderGeometry(0.4,0.4,0.2,24),
     new THREE.MeshStandardMaterial({color:0x111111})
    );
    wheel.rotation.x=Math.PI/2;
    wheel.position.set(x,0.4,z);
    object.add(wheel);
   }
  }
 }
 else if(category==="tree"){
  const trunk=new THREE.Mesh(
   new THREE.CylinderGeometry(0.2,0.3,2),
   new THREE.MeshStandardMaterial({color:"#754321"})
  );
  trunk.position.y=1;
  object.add(trunk);
  const leaves=new THREE.Mesh(
   new THREE.SphereGeometry(1.3,24,20),
   new THREE.MeshStandardMaterial({color:"#278344"})
  );
  leaves.position.y=2.7;
  object.add(leaves);
 }
 else{
  cube(0,1,0,2,2,2);
  const sphere=new THREE.Mesh(
   new THREE.SphereGeometry(0.6,24,20),mat
  );
  sphere.position.y=2.4;
  object.add(sphere);
 }

 camera.position.set(5,5,7);
 controls.target.set(0,1,0);
 controls.update();
};

window.reset3D=function(){
 camera.position.set(5,5,7);
 controls.target.set(0,1,0);
 controls.update();
};
</script>

<script>
const canvas=document.getElementById("canvas");
const ctx=canvas.getContext("2d");
const video=document.getElementById("video");

let drawing=false;
let previous=null;
let handCamera=null;
let undoStack=[];

function saveUndo(){
 undoStack.push(canvas.toDataURL());
 if(undoStack.length>20)undoStack.shift();
}

function undo(){
 if(!undoStack.length)return;
 const img=new Image();
 img.onload=()=>ctx.drawImage(img,0,0);
 img.src=undoStack.pop();
}

function clearCanvas(){
 saveUndo();
 ctx.clearRect(0,0,canvas.width,canvas.height);
}

canvas.addEventListener("pointerdown",e=>{
 saveUndo();
 drawing=true;
 const r=canvas.getBoundingClientRect();
 previous={
  x:(e.clientX-r.left)*canvas.width/r.width,
  y:(e.clientY-r.top)*canvas.height/r.height
 };
});

canvas.addEventListener("pointermove",e=>{
 if(!drawing)return;
 const r=canvas.getBoundingClientRect();
 const x=(e.clientX-r.left)*canvas.width/r.width;
 const y=(e.clientY-r.top)*canvas.height/r.height;
 drawLine(x,y);
});

window.addEventListener("pointerup",()=>{
 drawing=false;previous=null;
});

function drawLine(x,y){
 if(!previous)return;
 ctx.beginPath();
 ctx.moveTo(previous.x,previous.y);
 ctx.lineTo(x,y);
 ctx.lineWidth=document.getElementById("size").value;
 ctx.strokeStyle=document.getElementById("color").value;
 ctx.lineCap="round";
 ctx.stroke();
 previous={x,y};
}

async function startCamera(){
 try{
  const hands=new Hands({
   locateFile:file=>
   `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`
  });

  hands.setOptions({
   maxNumHands:1,
   modelComplexity:1,
   minDetectionConfidence:0.7,
   minTrackingConfidence:0.7
  });

  hands.onResults(results=>{
   if(!results.multiHandLandmarks?.length){
    drawing=false;previous=null;
    return;
   }

   const p=results.multiHandLandmarks[0];
   const indexUp=p[8].y<p[6].y;
   const middleDown=p[12].y>p[10].y;

   if(indexUp&&middleDown){
    if(!drawing){
     saveUndo();
     previous=null;
    }
    drawing=true;
    drawLine((1-p[8].x)*canvas.width,p[8].y*canvas.height);
    document.getElementById("status").textContent="Drawing...";
   }else{
    drawing=false;previous=null;
    document.getElementById("status").textContent="Hand detected";
   }
  });

  handCamera=new Camera(video,{
   onFrame:async()=>await hands.send({image:video}),
   width:640,height:480
  });

  await handCamera.start();
  document.getElementById("status").textContent="Camera running";
 }catch(e){
  alert("Camera error: "+e.message);
 }
}

function stopCamera(){
 if(handCamera)handCamera.stop();
 video.srcObject?.getTracks().forEach(t=>t.stop());
 document.getElementById("status").textContent="Camera stopped";
}

let analysis=null;

async function analyze(){
 document.getElementById("result").textContent="Gemini analyzing...";

 try{
  const response=await fetch("/analyze",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({
    image:canvas.toDataURL("image/png")
   })
  });

  const data=await response.json();
  if(!response.ok)throw new Error(data.error);

  analysis=data;
  document.getElementById("result").textContent=
   "Object: "+data.object_name+
   "\nCategory: "+data.category+
   "\nDescription: "+data.description+
   "\nConfidence: "+data.confidence+"%";
 }catch(e){
  document.getElementById("result").textContent="Error: "+e.message;
 }
}

async function make3D(){
 const resultBox=document.getElementById("result");

 if(!analysis){
  resultBox.textContent="Analyzing your drawing with Gemini...";
  await analyze();
  if(!analysis){
   resultBox.textContent += "\n\n3D generation stopped because Gemini analysis did not complete. Check the error above, then try Analyze with Gemini again.";
   return;
  }
 }

 if(typeof window.build3D !== "function"){
  resultBox.textContent="3D viewer did not load. Refresh the page (Ctrl + F5) and check your internet connection for the Three.js libraries.";
  return;
 }

 window.build3D(analysis.category,analysis.color);
 resultBox.textContent += "\n\n3D model generated successfully.";
}
</script>

</body>
</html>
"""


# ==========================================
# FLASK ROUTES
# ==========================================

@app.route("/")
def home():
    return Response(HTML, mimetype="text/html")


@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        image = data["image"].split(",", 1)[1]
        image_bytes = base64.b64decode(image)

        prompt = """
        Identify the hand-drawn object.
        Return only JSON:
        {
          "object_name":"name",
          "category":"house, car, tree or generic",
          "description":"short description",
          "confidence":90,
          "color":"#d9b66f"
        }
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                prompt,
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/png"
                )
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        result = json.loads(response.text)
        allowed = {"house", "car", "tree", "generic"}

        if result.get("category") not in allowed:
            result["category"] = "generic"

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({"status": "running"})


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":
    print("\nGesture 3D Studio is ready!")
    print("Open: http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
