"use strict";

// These are API-contract checks with test doubles, not a browser rendering test.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync("scripts/templates/site.js", "utf8").replace(/initialize\(\);\s*$/, "");

class Node {
  constructor(tag) {
    this.tagName = tag;
    this.children = [];
    this.attributes = {};
    this.events = {};
    this.style = {setProperty: function () {}};
    this.value = "";
    this.checked = false;
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  setAttribute(key, value) { this.attributes[key] = value; }
  addEventListener(key, handler) { this.events[key] = handler; }
  remove() { this.removed = true; }
}

/** Use coincident fixtures plus a distant province point to catch dropped markers. */
function project(id, lat, lon, precision) {
  return {project_id: id, name: "Synthetic " + id, lat: lat, lon: lon, geo_precision: precision,
    province: "QC", city: precision === "province" ? "" : "Montréal", status: "operational",
    capacity_mw: "1.60", capacity_mw_type: "unspecified", auto_tags: "", owners_backers: "",
    developer_operator: "Fixture operator", backer_types: "", use_case: ""};
}

/** Keep only the DOM and Leaflet methods the application actually calls. */
function environment(failNetwork) {
  const nodes = new Map();
  const assets = [];
  const log = {bounds: [], selections: [], cssAndScripts: assets};
  const projects = [project("P001", "45", "-73", "city"), project("P002", "45", "-73", "city"), project("P003", "56", "-116", "province")];
  const mapAssets = {};
  for (const name of ["leaflet_css", "cluster_css", "leaflet_js", "cluster_js"]) {
    mapAssets[name] = {url: "https://example.com/" + name, integrity: "sha384-fixture"};
  }
  const payload = {projects: projects, evidence: [], deals: [], outline: {geometry: {}}, map_assets: mapAssets};
  const document = {
    getElementById: function (id) {
      if (!nodes.has(id)) nodes.set(id, new Node("div"));
      return nodes.get(id);
    },
    createElement: function (tag) { return new Node(tag); },
    head: {append: function (node) {
      assets.push(node);
      if (failNetwork) node.onerror();
      else node.onload();
    }}
  };
  document.getElementById("tracker-data").textContent = JSON.stringify(payload);
  const map = {
    setView: function () {}, addLayer: function () {}, invalidateSize: function () {},
    fitBounds: function (bounds, options) { log.bounds.push({points: bounds.points, options: options}); }
  };
  const group = {
    layers: [],
    clearLayers: function () { this.layers = []; },
    addLayer: function (marker) { this.layers.push(marker); },
    getBounds: function () {
      const points = this.layers.map(function (marker) { return marker.point; });
      return {points: points, isValid: function () { return points.length > 0; }};
    },
    zoomToShowLayer: function (marker, callback) { log.selections.push(marker); callback(); }
  };
  const L = {
    map: function () { return map; },
    geoJSON: function () { return {addTo: function () {}}; },
    markerClusterGroup: function (options) { group.options = options; return group; },
    divIcon: function (options) { return options; },
    marker: function (point, options) {
      return {point: point, options: options, events: {},
        bindPopup: function (content) { this.popup = content; },
        on: function (name, handler) { this.events[name] = handler; },
        openPopup: function () { this.opened = true; }};
    }
  };
  const context = vm.createContext({document: document, L: L, setTimeout: setTimeout, clearTimeout: clearTimeout});
  vm.runInContext(source, context);
  return {context: context, document: document, projects: projects, group: group, log: log};
}

/** Evaluate the real application functions, keeping assertions in this test file. */
function run(env, code) { return vm.runInContext(code, env.context); }

async function main() {
  const env = environment(false);
  run(env, "renderMap(data.projects)");
  assert.equal(env.log.cssAndScripts.length, 0, "Deals must not request map libraries");
  assert.equal(env.document.getElementById("map-project-list").children.length, 3);
  run(env, "state.tab = 'map'; renderMap(data.projects)");
  await run(env, "mapLoadPromise");
  assert.equal(env.log.cssAndScripts.length, 4);
  assert.equal(env.log.cssAndScripts[2].src, "https://example.com/leaflet_js");
  assert.equal(env.log.cssAndScripts[3].src, "https://example.com/cluster_js");
  assert.ok(env.log.cssAndScripts.every(function (asset) { return asset.integrity && asset.crossOrigin === "anonymous"; }));
  assert.equal(env.group.layers.length, 3, "Coincident projects must remain distinct markers");
  assert.equal(env.group.options.spiderfyOnMaxZoom, true);
  assert.equal(env.group.options.zoomToBoundsOnClick, true);
  assert.equal(env.log.bounds[0].points.length, 3, "Initial fit includes every marker, including province points");
  assert.ok(env.log.bounds[0].points.some(function (point) { return point[0] === 56 && point[1] === -116; }));
  const cluster = env.group.options.iconCreateFunction({getChildCount: function () { return 3; }});
  assert.equal(cluster.html.textContent, "3", "Cluster displays its project count");
  for (let i = 0; i < env.projects.length; i += 1) {
    run(env, "selectMapProject(data.projects[" + i + "])");
    assert.equal(env.log.selections[i], env.group.layers[i]);
    assert.equal(env.group.layers[i].opened, true);
    assert.ok(env.group.layers[i].options.title.includes(env.projects[i].geo_precision + " precision"));
  }
  assert.equal(run(env, "coordinateText(data.projects[0])"), "45, -73 · city precision");
  assert.equal(run(env, "capacityText(data.projects[0])"), "1.60 MW · unspecified");
  run(env, "updateMapMarkers([data.projects[2]])");
  assert.equal(env.group.layers.length, 1, "Filtered-out projects leave the cluster group");
  assert.equal(run(env, "projectMarkers.size"), 1);
  run(env, "updateMapMarkers([])");
  assert.equal(env.group.layers.length, 0);
  assert.equal(env.log.bounds.length, 2, "Empty filters must not fit invalid bounds");

  const failed = environment(true);
  run(failed, "state.tab = 'map'; renderMap(data.projects)");
  await run(failed, "mapLoadPromise");
  assert.ok(failed.document.getElementById("map-status").textContent.startsWith("Map unavailable:"));
  run(failed, "selectMapProject(data.projects[1])");
  assert.equal(failed.document.getElementById("map-selection").children[1].children[0].textContent, "P002 · Synthetic P002");
  assert.equal(failed.document.getElementById("map-project-list").children.length, 3);
  assert.equal(run(failed, "mapView"), null);
  console.log("Map API-contract checks passed: loading, clusters, every project, bounds, filters and CDN failure. Browser rendering remains a separate check.");
}

main().catch(function (error) { console.error(error); process.exitCode = 1; });
