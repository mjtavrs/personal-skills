// Validate this repository's deliberately minimal Agent Skills subset (Node.js 18+).
import { readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { join } from "node:path";
function validate(entries){
  const errors=[];const names=new Set();
  for(const [path,content] of Object.entries(entries)){
    if(!path.endsWith("/SKILL.md"))continue;
    const match=path.match(/^skills\/([^/]+)\/SKILL\.md$/);
    if(!match){errors.push(path+": noncanonical path");continue;}
    const name=match[1];
    if(!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(name)||name.length>64)errors.push(path+": invalid name");
    if(names.has(name))errors.push(path+": duplicate name");names.add(name);
    const m=content.match(/^---\r?\nname: ([a-z0-9-]+)\r?\ndescription: ([^\r\n]+)\r?\n---\r?\n([\s\S]+)$/);
    if(!m){errors.push(path+": expected minimal frontmatter and body");continue;}
    if(m[1]!==name)errors.push(path+": name mismatch");
    const d=m[2].trim();
    if(!d||d.length>1024||/[:][ \t]|[ \t]#|^[!&*|>{[\"'@%\`]|^(?:true|false|null|~|\d+)$/i.test(d))errors.push(path+": invalid plain description");
    if(!m[3].trim()||m[3].split(/\r?\n/).length>500)errors.push(path+": empty or oversized body");
  }
  if(!names.size)errors.push("No skills found");
  return errors;
}
const root=fileURLToPath(new URL("../../", import.meta.url));
const entries={};
for (const dir of readdirSync(join(root,"skills"),{withFileTypes:true})) {
  if (!dir.isDirectory()) continue;
  const path="skills/"+dir.name+"/SKILL.md";
  try { entries[path]=readFileSync(join(root,path),"utf8"); }
  catch (err) { console.error(path+": "+err.message); process.exitCode=1; }
}
for (const dir of readdirSync(root,{withFileTypes:true})) {
  if (!dir.isDirectory() || dir.name==="skills" || dir.name.startsWith(".")) continue;
  const path=dir.name+"/SKILL.md";
  try { entries[path]=readFileSync(join(root,path),"utf8"); } catch (err) { if(err.code!=="ENOENT") {console.error(err.message);process.exitCode=1;} }
}
const errors=validate(entries);
if(errors.length){console.error(errors.join("\n"));process.exitCode=1;}
if(!process.exitCode)console.log("Validated "+Object.keys(entries).length+" skill files.");
