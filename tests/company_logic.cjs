/* Exercise the real picker and print lifecycle without claiming browser rendering. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

class Node {
  constructor() { this.value = ""; this.children = []; this.events = {}; this.dataset = {}; this.hidden = false; this.open = false; }
  append(node) { this.children.push(node); }
  replaceChildren() { this.children = []; this.value = ""; }
  addEventListener(name, action) { this.events[name] = action; }
}
const companies = [
  {company_id:"C001", canonical_name:"eStruxture", aliases:"eStruxture"},
  {company_id:"C002", canonical_name:"Hut 8", aliases:"Hut 8;Hut 8 Mining Corp."},
  {company_id:"C003", canonical_name:"Montréal fixture", aliases:"Montréal fixture"}
];
const nodes = {};
for (const id of ["company-picker", "company-search", "company-empty", "print-company"]) nodes[id] = new Node();
const briefs = companies.map(function (company) {
  const node = new Node(); node.dataset.company = company.company_id; return node;
});
const details = [new Node(), new Node()];
details[1].open = true;
const events = {};
let prints = 0;
const document = {
  getElementById(id) {
    if (id === "tracker-data") return {textContent:JSON.stringify({companies, projects:[], deals:[], evidence:[]})};
    return nodes[id];
  },
  createElement() { return new Node(); },
  querySelectorAll(selector) {
    if (selector === "[data-company]") return briefs;
    if (selector === ".company-brief:not([hidden]) details") return details;
    throw new Error("Unexpected selector " + selector);
  }
};
const window = {addEventListener(name, action) { events[name] = action; }, print() { prints += 1; }};
const context = vm.createContext({document, window});
vm.runInContext(fs.readFileSync("scripts/templates/site.js", "utf8").replace(/initialize\(\);\s*$/, ""), context);
vm.runInContext("attachCompanyControls()", context);
assert.equal(nodes["company-picker"].value, "C001");
assert.deepEqual(briefs.map(b => b.hidden), [false,true,true]);
assert.equal(nodes["company-picker"].children.length, 3);
nodes["company-search"].value = "mining corp";
nodes["company-search"].events.input();
assert.equal(nodes["company-picker"].value, "C002");
assert.deepEqual(briefs.map(b => b.hidden), [true,false,true]);
nodes["company-search"].value = "missing company";
nodes["company-search"].events.input();
assert.equal(nodes["company-empty"].hidden, false);
assert.equal(nodes["print-company"].disabled, true);
assert.ok(briefs.every(b => b.hidden));
nodes["company-search"].value = "montreal";
nodes["company-search"].events.input();
assert.equal(nodes["company-picker"].value, "C003");
nodes["company-search"].value = "";
nodes["company-search"].events.input();
assert.equal(nodes["company-picker"].value, "C003");
nodes["company-picker"].value = "C001";
nodes["company-picker"].events.change();
assert.deepEqual(briefs.map(b => b.hidden), [false,true,true]);
nodes["print-company"].events.click();
assert.equal(prints, 1);
events.beforeprint();
assert.deepEqual(details.map(d => d.open), [true,true]);
events.afterprint();
assert.deepEqual(details.map(d => d.open), [false,true]);
console.log("Company picker, alias search, empty state, switching and print-state assertions passed; rendering not covered.");
