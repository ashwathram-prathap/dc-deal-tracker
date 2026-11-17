/* Exercise the actual vanilla-JS filter and formatting functions, without a DOM renderer. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const controls = {};
for (const name of ["search", "province", "deal-type", "deal-status", "project-status", "backer-type", "use-case", "tag", "backed", "recent"]) {
  controls["filter-" + name] = {value: "", checked: false};
}
const projects = [
  {project_id:"P001", name:"Montréal fixture", province:"QC", city:"Montréal", status:"operational", capacity_mw:"10.25",
   capacity_mw_type:"it_load", geo_precision:"city", lat:"45.5", lon:"-73.5", owners_backers:"Fixture Fund",
   backer_types:"pension", use_case:"colocation", auto_tags:"pe_infra_pension_backed;recent_transaction"},
  {project_id:"P002", name:"Toronto fixture", province:"ON", city:"Toronto", status:"announced", capacity_mw:"100.1",
   capacity_mw_type:"grid_power", geo_precision:"city", lat:"43.6", lon:"-79.3", owners_backers:"",
   backer_types:"", use_case:"ai_compute", auto_tags:"recent_transaction"},
  {project_id:"P003", name:"Province fixture", province:"AB", city:"", status:"", capacity_mw:"",
   capacity_mw_type:"", geo_precision:"province", lat:"55", lon:"-115", owners_backers:"Fixture Fund",
   backer_types:"infrastructure_fund", use_case:"", auto_tags:"pe_infra_pension_backed"}
];
const deals = [
  {deal_id:"D001", date:"2023-01-01", deal_type:"acquisition", project_ids:"P001", status:"closed", value_amount:"100", value_currency:"CAD", summary:"Old linked acquisition"},
  {deal_id:"D002", date:"2026-01-01", deal_type:"debt_financing", project_ids:"P001;P002", status:"announced", value_amount:"10", value_currency:"USD", summary:"Multi-project financing"},
  {deal_id:"D003", date:"2026-02-01", deal_type:"partnership", project_ids:"", status:"announced", value_amount:"", value_currency:"", summary:"Unlinked fixture"}
];
const payload = {projects, deals, evidence: [], summary:{}};
const document = {
  getElementById: function (id) {
    if (id === "tracker-data") return {textContent: JSON.stringify(payload)};
    return controls[id];
  }
};
const context = vm.createContext({document, console});
let source = fs.readFileSync(path.join(root, "scripts/templates/site.js"), "utf8");
assert.ok(source.endsWith("initialize();\n"));
// Only skip DOM initialization; tests execute functions from the real production file.
source = source.slice(0, - "initialize();\n".length);
vm.runInContext(source, context);
let passed = 0;
function check(expression, expected) {
  const result = JSON.parse(JSON.stringify(vm.runInContext(expression, context)));
  assert.deepEqual(result, expected, expression);
  passed += 1;
}
function reset() {
  for (const input of Object.values(controls)) { input.value = ""; input.checked = false; }
}

check("visibleDeals().map(row => row.deal_id)", ["D001", "D002", "D003"]);
controls["filter-backed"].checked = true;
check("visibleDeals().map(row => row.deal_id)", ["D001", "D002"]);
check("visibleProjects().map(row => row.project_id)", ["P001", "P003"]);
controls["filter-recent"].checked = true;
check("visibleProjects().map(row => row.project_id)", ["P001"]);
// An older deal remains included when its linked project has a newer transaction.
check("visibleDeals().map(row => row.deal_id)", ["D001", "D002"]);
controls["filter-province"].value = "ON";
// The pension project and Ontario project cannot satisfy different parts of one filter.
check("visibleDeals().map(row => row.deal_id)", []);
reset();
controls["filter-search"].value = "montreal";
check("visibleDeals().map(row => row.deal_id)", ["D001", "D002"]);
controls["filter-search"].value = "no such source record";
check("visibleDeals().length", 0);
reset();
controls["filter-backer-type"].value = "unreported";
check("visibleProjects().map(row => row.project_id)", ["P002"]);
reset();
controls["filter-deal-type"].value = "acquisition";
controls["filter-deal-status"].value = "closed";
check("visibleDeals().map(row => row.deal_id)", ["D001"]);
reset();
check("sortedRows(data.projects, 'projects').map(row => row.project_id)", ["P001", "P003", "P002"]);
vm.runInContext("state.sort.projects={field:'capacity_mw',direction:-1}", context);
check("sortedRows(data.projects, 'projects').map(row => row.project_id)", ["P002", "P001", "P003"]);
check("capacityText(data.projects[0])", "10.25 MW · it_load");
check("capacityText(data.projects[2])", "MW unreported");
check("locationText(data.projects[2])", "AB · province precision");
check("coordinateText(data.projects[2])", "55, -115 · province precision");
check("numberText('123456.123456789')", "123,456.123456789");
check("moneyText('100','USD')", "USD 100");
console.log(passed + " JavaScript logic assertions passed; DOM rendering is not covered.");
