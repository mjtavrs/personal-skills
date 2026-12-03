// Validate approved handoff packet metadata and reference integrity; Node.js 18+.
import { readFileSync, realpathSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, resolve, relative, isAbsolute, sep } from "node:path";

function validateHandoff(data,{fixture=false,resolveReference=()=>null}={}){
  const errors=[];
  const nonempty=v=>typeof v==="string"&&v.trim().length>0;
  const object=v=>v!==null&&typeof v==="object"&&!Array.isArray(v);
  const list=(v,label)=>{if(!Array.isArray(v)||!v.length){errors.push(label+" must be a nonempty array");return [];}return v;};
  const requireString=(v,label)=>{if(!nonempty(v))errors.push(label+" must be nonempty");};
  const ids=(items,label)=>{const seen=new Set();for(const item of items){if(!object(item)){errors.push(label+" entry must be an object");continue;}if(!nonempty(item.id)||seen.has(item.id))errors.push(label+" IDs must be nonempty and unique");seen.add(item.id);}};
  if(!object(data))return ["manifest must be an object"];
  if(data.schemaVersion!==1)errors.push("schemaVersion must be 1");
  requireString(data.id,"id");requireString(data.revision,"revision");
  if(!object(data.source)||!(fixture?["fixture"]:["figma","local"]).includes(data.source.kind))errors.push("invalid source kind");
  requireString(data.source?.reference,"source.reference");
  if(data.source?.kind==="figma"){
    try{const u=new URL(data.source.reference);if(u.protocol!=="https:"||!["figma.com","www.figma.com"].includes(u.hostname)||!/^\/design\/[^/]+/.test(u.pathname)||!u.searchParams.get("node-id"))errors.push("Figma reference must identify a design node");}catch{errors.push("invalid Figma URL");}
  }
  const approval=data.approval;
  if(!object(approval)||approval.status!==(fixture?"fixture":"approved")||approval.revision!==data.revision)errors.push("approval must match revision and mode");
  if(!fixture){requireString(approval?.by,"approval.by");if(!nonempty(approval?.at)||!Number.isFinite(Date.parse(approval.at)))errors.push("approval.at must be a valid date");}
  const screens=list(data.screens,"screens");ids(screens,"screens");
  for(const screen of screens){
    if(!object(screen))continue;
    requireString(screen.frame,"screen.frame");requireString(screen.behavior,"screen.behavior");
    if(!Number.isInteger(screen.viewport?.width)||screen.viewport.width<=0||!Number.isInteger(screen.viewport?.height)||screen.viewport.height<=0)errors.push("viewport dimensions must be positive integers");
    for(const state of list(screen.states,"screen.states"))requireString(state,"state");
    const ref=screen.reference;
    if(!object(ref)||!nonempty(ref.path)||!["png","jpg","jpeg","webp",...(fixture?["svg"]:[])].includes(ref.path.split(".").pop().toLowerCase())||!/^[a-f0-9]{64}$/.test(ref.sha256??"")){errors.push("invalid reference path or SHA-256");continue;}
    if(!/^[A-Za-z0-9._/-]+$/.test(ref.path)||ref.path.split("/").some(p=>p===""||p==="."||p==="..")){errors.push("reference path must remain inside packet");continue;}
    try{if(resolveReference(ref.path)!==ref.sha256)errors.push("reference missing or hash mismatch: "+ref.path);}catch{errors.push("reference unreadable or outside packet: "+ref.path);}
  }
  if(!object(data.tokens)||!Object.keys(data.tokens).length)errors.push("tokens must be a nonempty object");
  else for(const [k,v] of Object.entries(data.tokens)){requireString(k,"token key");requireString(v,"token value");}
  for(const c of list(data.components,"components")){if(!object(c)){errors.push("component must be an object");continue;}requireString(c.design,"component.design");requireString(c.code,"component.code");if(!["existing","planned","not-applicable"].includes(c.status))errors.push("invalid component status");}
  const criteria=list(data.acceptance,"acceptance");ids(criteria,"acceptance");for(const c of criteria)requireString(c?.check,"acceptance.check");
  if(!Array.isArray(data.openDecisions)||data.openDecisions.length)errors.push("openDecisions must be an empty array before implementation");
  return errors;
}

const args=process.argv.slice(2);
const fixtureMode=args[0]==="--fixture";
const input=fixtureMode?args.slice(1):args;
if(input.length!==1){console.error("Usage: node validate-handoff.mjs [--fixture] <manifest.json>");process.exit(1);}
try{
  const manifest=realpathSync(input[0]);
  const root=dirname(manifest);
  const data=JSON.parse(readFileSync(manifest,"utf8"));
  const errors=validateHandoff(data,{fixture:fixtureMode,resolveReference:path=>{
    const actual=realpathSync(resolve(root,path));
    const rel=relative(root,actual);
    if(rel===".."||rel.startsWith(".."+sep)||isAbsolute(rel)||!statSync(actual).isFile())throw new Error("unsafe path");
    return createHash("sha256").update(readFileSync(actual)).digest("hex");
  }});
  if(errors.length){console.error(errors.join("\n"));process.exitCode=1;}
  else console.log("Validated "+data.screens.length+" screen(s) in "+data.id+" ("+(fixtureMode?"fixture":"approved metadata") +").");
}catch(err){console.error(err.message);process.exitCode=1;}
