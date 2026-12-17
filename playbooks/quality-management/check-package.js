// Read-only clean-extraction package checker; Node standard library.
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const root=__dirname;
const read=rel=>fs.readFileSync(path.join(root,...rel.split("/")),"utf8");

// 1. Manifest: one "sha256  path" row per file, unique, no traversal; checksums match regular files.
const entries=read("SHA256SUMS.txt").trimEnd().split("\n");const seen=new Set();
for(const row of entries){
  const m=/^([a-f0-9]{64})  ((?:[A-Za-z0-9_.-]+\/)*[A-Za-z0-9_.-]+)$/.exec(row);
  if(!m||seen.has(m[2])||m[2].split("/").some(s=>s==="."||s===".."))throw Error("bad manifest row");
  seen.add(m[2]);const file=path.join(root,...m[2].split("/"));
  if(!fs.lstatSync(file).isFile()||crypto.createHash("sha256").update(fs.readFileSync(file)).digest("hex")!==m[1])throw Error("checksum mismatch "+m[2]);
}

// 2. Whole package tree: only regular files and directories, and every file is in the manifest.
const walk=(dir,rel)=>fs.readdirSync(dir).flatMap(n=>{const p=path.join(dir,n),r=rel?rel+"/"+n:n,st=fs.lstatSync(p);
  if(st.isDirectory())return walk(p,r);if(!st.isFile())throw Error("non-regular file "+r);return [r];});
// The release build adds these beside the package; they are not in its manifest.
const added=["LICENSE","LICENSING.md","DISCLAIMER.md","LICENSES/Apache-2.0.txt","SOURCE.txt"];
const all=walk(root,"");
// It also adds shared recipes, exactly those in RECIPES.sha256, which the manifest covers. In a release copy (SOURCE.txt
// or a RECIPES folder present) every listed recipe must be here with its SHA-256, and no other recipe file may be.
const pinned=read("RECIPES.sha256").trimEnd().split("\n").map(r=>{const m=/^([a-f0-9]{64}) {2}(recipes\/[A-Za-z0-9_.\/-]+)$/.exec(r);if(!m||m[2].split("/").includes(".."))throw Error("bad RECIPES.sha256 row");return [m[2],m[1]];});
const release=all.includes("SOURCE.txt")||all.some(n=>n.startsWith("RECIPES/"));
// RECIPES.sha256 names each recipe as in the repository (recipes/...); the ZIP holds the folder as RECIPES/.
const recipes=new Map(release?pinned.map(([n,s])=>["RECIPES/"+n.slice("recipes/".length),s]):[]);
for(const [name,sum] of recipes){if(!all.includes(name)||crypto.createHash("sha256").update(fs.readFileSync(path.join(root,name))).digest("hex")!==sum)throw Error("recipe missing or changed "+name);}
const files=all.filter(n=>!added.includes(n)&&!recipes.has(n));
for(const name of files){if(name!=="SHA256SUMS.txt"&&!seen.has(name))throw Error("unexpected "+name);}

// 3. Required files (data-driven list; subfolders included).
const required=["START_HERE.md","WHY_THIS_PLAYBOOK_EXISTS.md","CORE_RULES.md","MASTER_PLAYBOOK.md","ROUTES.md","RECORDS.md","DEPLOYMENT.md","CONFIG.template.json","UPSTREAM.md","COMMON_PIN.md","VALIDATION.md","CHANGELOG.md","policy-model.js","check-package.js","COOKBOOK.md","CONTROL_AND_INTERFACES.md","KNOWN_LIMITS.md","REVIEW.md","FORMS/README.md","AGENTS/README.md","BOOTSTRAP/FIRST_HOUR.md"];
for(const name of required){if(!seen.has(name))throw Error("missing "+name);}

// 3b. Common architecture pin: COMMON_PIN.md must record a SHA-256. The pinned contract is not published with this
// package. Strict mode, --contract <file>: the file must exist and match the pin, or the check fails. Without it
// the pin is not asserted, and the result says so.
const pin=read("COMMON_PIN.md").match(/SHA-256: ([a-f0-9]{64})/);
if(!pin)throw Error("COMMON_PIN.md records no SHA-256");
const at=process.argv.indexOf("--contract"),contract=at>0?process.argv[at+1]:null;
if(at>0&&!contract)throw Error("--contract needs a file path");
if(contract){
  if(!fs.existsSync(contract)||!fs.statSync(contract).isFile())throw Error("contract file missing: "+contract);
  if(crypto.createHash("sha256").update(fs.readFileSync(contract)).digest("hex")!==pin[1])throw Error("contract file does not match the SHA-256 pinned in COMMON_PIN.md");
}
const pinResult=contract?"contract digest matches the pinned revision":"content checks only, compatibility not asserted";

// 4. Safe defaults (unchanged).
const p=JSON.parse(read("CONFIG.template.json"));
if(p.external_actions_enabled!==false||p.autonomy!=="L0"||p.default_mode!=="DISABLED/SHADOW"||Object.values(p.route_modes).some(x=>x!=="DISABLED/SHADOW")||p.caps.max_exposure_minor!==0||p.caps.max_actions!==0||p.loop_schedule.enabled!==false)throw Error("unsafe defaults");

// 5. Practitioner layer: every route has a Forms line whose links resolve; every form is linked and complete.
const routes=read("ROUTES.md").split(/^### /m).filter(b=>/^R\d\d /.test(b));
if(routes.length!==Object.keys(p.route_modes).length)throw Error("route count differs from route_modes");
const linked=new Set();
for(const b of routes){
  const line=b.split("\n").find(l=>l.startsWith("Forms:"));
  if(!line)throw Error("route without Forms line: "+b.slice(0,3));
  for(const m of line.matchAll(/\]\((FORMS\/[A-Z0-9_]+\.md)\)/g)){if(!seen.has(m[1]))throw Error("broken form link "+m[1]);linked.add(m[1]);}
}
const sections=["Purpose","When to use (and when not)","Inputs and evidence","Template","How an agent runs it","Quality checklist","Worked example","Common mistakes"];
const templates=files.filter(f=>/^FORMS\/(?!README\.md$)[A-Z0-9_]+\.md$/.test(f));
const index=read("FORMS/README.md");
for(const t of templates){
  if(!linked.has(t))throw Error("form not linked from any route "+t);
  if(!index.includes("]("+t.slice(6)+")"))throw Error("form not in FORMS/README.md "+t);
  const text=read(t);let at=-1;
  for(const h of sections){const i=text.indexOf("\n## "+h+"\n");if(i<=at)throw Error("template "+t+" missing or misordered section "+h);at=i;}
  if(!/\*Fictional example\. Fernhill/.test(text))throw Error("worked example not labelled fictional "+t);
  if(!/\*\*What the agent may not do alone\.\*\*/.test(text))throw Error("template "+t+" missing may-not boundary");
}
const roles=files.filter(f=>/^AGENTS\/(?!README\.md$)[a-z0-9-]+\.md$/.test(f));const roster=read("AGENTS/README.md");
for(const r of roles){if(!roster.includes("]("+r.slice(7)+")"))throw Error("role file not in AGENTS/README.md "+r);}
// Adversarial review finding: no role file may carve an exception into the human-only hold lift.
for(const r of roles){for(const sentence of read(r).split(/(?<=[.;])\s+/)){if(/\blift/i.test(sentence)&&/\b(unless|except)\b/i.test(sentence))throw Error("role file allows an exception to the human-only hold lift: "+r);}}

// 6. House style: no en or em dashes in authored text.
for(const f of files.filter(f=>/\.(md|json|js|txt)$/.test(f)))if(/[\u2013\u2014]/.test(read(f)))throw Error("en or em dash in "+f);

console.log((contract?"DIGEST OK":"CONTENT OK")+": package integrity and safe defaults: "+seen.size+" files; "+routes.length+" routes with Forms lines; "+templates.length+" forms linked and complete; "+roles.length+" role files; "+pinResult);
