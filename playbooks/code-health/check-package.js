// Read-only clean-extraction package checker; Node standard library.
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const root=__dirname;
const read=rel=>fs.readFileSync(path.join(root,...rel.split("/")),"utf8");
const digest=file=>crypto.createHash("sha256").update(fs.readFileSync(file)).digest("hex");

// 1. Manifest: one "sha256  path" row per file, unique, no traversal; checksums match regular files.
const entries=read("SHA256SUMS.txt").trimEnd().split("\n");const seen=new Set();
for(const row of entries){
  const m=/^([a-f0-9]{64})  ((?:[A-Za-z0-9_.-]+\/)*[A-Za-z0-9_.-]+)$/.exec(row);
  if(!m||seen.has(m[2])||m[2].split("/").some(s=>s==="."||s===".."))throw Error("bad manifest row");
  seen.add(m[2]);const file=path.join(root,...m[2].split("/"));
  if(!fs.lstatSync(file).isFile()||digest(file)!==m[1])throw Error("checksum mismatch "+m[2]);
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
for(const [name,sum] of recipes){if(!all.includes(name)||digest(path.join(root,name))!==sum)throw Error("recipe missing or changed "+name);}
const files=all.filter(n=>!added.includes(n)&&!recipes.has(n));
for(const name of files){if(name!=="SHA256SUMS.txt"&&!seen.has(name))throw Error("unexpected "+name);}

// 3. Required files.
const required=["START_HERE.md","WHY_THIS_PLAYBOOK_EXISTS.md","CORE_RULES.md","MASTER_PLAYBOOK.md","ROUTES.md","DEPLOYMENT.md","COMMON_PIN.md","VALIDATION.md","CHANGELOG.md","check-package.js","COOKBOOK.md","CONTROL_AND_INTERFACES.md","KNOWN_LIMITS.md","REVIEW.md","NOTICE.md","FORMS/README.md","AGENTS/README.md","BOOTSTRAP/FIRST_HOUR.md"];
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
  if(digest(contract)!==pin[1])throw Error("contract file does not match the SHA-256 pinned in COMMON_PIN.md");
}
const pinResult=contract?"contract digest matches the pinned revision":"content checks only, compatibility not asserted";

// 4. Routes: the index in ROUTES.md and the ROUTES folder name the same routes, every route starts
// DISABLED or SHADOW, and every form a route names exists.
const rows=read("ROUTES.md").split("\n").filter(l=>/^\| R\d\d \|/.test(l)).map(l=>l.split("|").map(c=>c.trim()));
if(!rows.length)throw Error("no route in ROUTES.md");
const routeFiles=new Set(),linked=new Set(),owners=[];
for(const [,id,title,owner,mode,,forms] of rows){
  const file=(title.match(/\]\((ROUTES\/R\d\d_[A-Z_]+\.md)\)/)||[])[1];
  if(!file||!file.startsWith("ROUTES/"+id+"_")||!seen.has(file))throw Error("route without its file "+id);
  routeFiles.add(file);owners.push([id,owner]);
  if(mode!=="SHADOW"&&mode!=="DISABLED")throw Error("unsafe starting mode "+id+" "+mode);
  const named=[...forms.matchAll(/\]\((FORMS\/[A-Z0-9_]+\.md)\)/g)].map(m=>m[1]);
  if(!named.length)throw Error("route names no form "+id);
  for(const f of named){if(!seen.has(f))throw Error("route "+id+" names a missing form "+f);linked.add(f);}
}
for(const f of files.filter(f=>f.startsWith("ROUTES/"))){if(!routeFiles.has(f))throw Error("route file not in ROUTES.md "+f);}

// 5. Forms: every form is in the forms index, and every form except the private profile is used by a route.
const index=read("FORMS/README.md");
const forms=files.filter(f=>/^FORMS\/(?!README\.md$)[A-Z0-9_]+\.md$/.test(f));
for(const f of forms){
  if(!index.includes("]("+f.slice(6)+")"))throw Error("form not in FORMS/README.md "+f);
  if(f!=="FORMS/PRIVATE_PROFILE.md"&&!linked.has(f))throw Error("form not linked from any route "+f);
}

// 6. Roles: every role file is in AGENTS/README.md, every file it names exists, and every route owner is a role in it.
const roster=read("AGENTS/README.md");
const roles=files.filter(f=>/^AGENTS\/(?!README\.md$)[a-z0-9-]+\.md$/.test(f));
for(const r of roles){if(!roster.includes("]("+r.slice(7)+")"))throw Error("role file not in AGENTS/README.md "+r);}
for(const m of roster.matchAll(/\]\(([a-z0-9-]+\.md)\)/g)){if(!seen.has("AGENTS/"+m[1]))throw Error("missing role file AGENTS/"+m[1]);}
const table=roster.split("\n").filter(l=>/^\| \[[a-z0-9-]+\.md\]/.test(l)).map(l=>l.split("|")[2].toLowerCase());
for(const [id,owner] of owners){
  for(const name of owner.toLowerCase().split(/, (?:with|challenged by) (?:the )?/)){
    if(!table.some(row=>row.includes(name.trim())))throw Error("route "+id+" names a role that is not in AGENTS/README.md: "+name);
  }
}

// 7. Relative links between the files of the package resolve.
for(const f of files.filter(f=>f.endsWith(".md")&&f!=="CHANGELOG.md")){
  for(const m of read(f).matchAll(/\]\(([^)#:\s]+)(?:#[^)]*)?\)/g)){
    const target=path.posix.normalize(path.posix.join(path.posix.dirname(f),m[1]));
    // The release build points a link to a shared recipe at the RECIPES folder beside the package.
    const known=[...seen,"SHA256SUMS.txt",...recipes.keys()],folder=target.replace(/\/?$/,"/");
    if(!target.startsWith("..")&&!known.some(n=>n===target||n.startsWith(folder)))throw Error("broken link in "+f+": "+m[1]);
  }
}

// 8. House style: no en or em dashes in authored text.
for(const f of files.filter(f=>/\.(md|json|js|txt)$/.test(f)))if(/[\u2013\u2014]/.test(read(f)))throw Error("en or em dash in "+f);

console.log((contract?"DIGEST OK":"CONTENT OK")+": package integrity and safe defaults: "+seen.size+" files; "+rows.length+" routes with their files and forms; "+forms.length+" forms; "+roles.length+" role files; "+pinResult);
