"use strict";

const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const acorn = require("acorn");

const commit = "0b70035ab849f3d79c3a873e94171c62b3d08cf5";
const upstream = "https://github.com/IvarK/AntimatterDimensionsSourceCode/blob";
const sourceRoot = process.argv[2];
if (!sourceRoot) throw new Error("Usage: node inventory.cjs SOURCE_DIRECTORY");

function walk(root) {
  return fs.readdirSync(path.join(sourceRoot, root), { withFileTypes: true })
    .flatMap(entry => {
      const file = path.posix.join(root, entry.name);
      return entry.isDirectory() ? walk(file) : [file];
    })
    .sort();
}

function propertyName(node) {
  if (!node?.key || node.computed) return undefined;
  return node.key.type === "Identifier" ? node.key.name : node.key.value;
}

function literal(node) {
  if (!node) return undefined;
  if (node.type === "Literal") return node.value;
  if (node.type === "ArrayExpression") {
    const values = node.elements.map(literal);
    return values.every(value => value !== undefined) ? values : undefined;
  }
  return undefined;
}

const tables = new Map(Object.entries({
  normalAchievements: "achievement", secretAchievements: "achievement",
  eternityChallenges: "challenge", infinityChallenges: "challenge", normalChallenges: "challenge",
  infinityUpgrades: "upgrade", breakInfinityUpgrades: "upgrade", dilationUpgrades: "upgrade",
  eternityUpgrades: "upgrade", realityUpgrades: "upgrade", imaginaryUpgrades: "upgrade",
  pelleUpgrades: "upgrade", pelleGalaxyGeneratorUpgrades: "upgrade", perkShop: "upgrade",
  eternityMilestones: "milestone", singularityMilestones: "milestone", pelleStrikes: "unlock",
  normalTimeStudies: "research", dilationTimeStudies: "research", ecTimeStudies: "research", perks: "research",
  "ra.pets": "game_specific", "ra.unlocks": "unlock", "v.runUnlocks": "achievement",
  "v.unlocks": "unlock", "teresa.unlocks": "unlock", "enslaved.progress": "milestone",
  "enslaved.unlocks": "unlock", ReplicantiUpgrade: "upgrade",
  alchemyResources: "currency", glyphTypes: "game_specific", glyphEffects: "game_specific",
  glyphSacrifice: "game_specific", pelleRifts: "game_specific", effarigUnlocks: "unlock",
}));

const fileIndex = [];
const candidates = [];
function add(file, node, group, key, kind, fields = {}, fieldLocators = {}) {
  const { line } = node.loc.start;
  candidates.push({
    id: `ad/${group}/${key}`, game_id: "ad", version_id: commit, name: String(fields.name ?? key),
    kind, group, key: String(key), status: "UNVERIFIED", coverage: "static_candidate",
    static_fields: fields, field_locators: fieldLocators,
    evidence: { url: `${upstream}/${commit}/${file}#L${line}`, commit, path: file, line, method: "source_review" },
  });
}

function extractTable(file, group, table, kind) {
  if (!table || !["ObjectExpression", "ArrayExpression"].includes(table.type)) return;
  const entries = table.type === "ArrayExpression" ? table.elements.map((value, index) => [index, value]) :
    table.properties.map(property => [propertyName(property), property.value]);
  for (const [key, entry] of entries) {
    if (group === "ReplicantiUpgrade" && entry?.callee?.type === "ClassExpression") {
      const locators = Object.fromEntries(entry.callee.body.body.map(method => [method.key.name, {
        line: method.loc.start.line, type: method.kind,
      }]));
      add(file, entry.callee, group, key, kind, {}, locators);
      continue;
    }
    const node = entry?.type === "CallExpression" ? entry.arguments[0] : entry;
    if (key === undefined || node?.type !== "ObjectExpression") continue;
    const fields = {};
    const locations = {};
    for (const property of node.properties) {
      const name = propertyName(property);
      if (name === undefined) continue;
      locations[name] = { line: property.loc.start.line, type: property.kind === "get" ? "Getter" : property.value.type };
      const value = literal(property.value);
      if (value !== undefined && !["description", "reward", "formatEffect"].includes(name)) fields[name] = value;
    }
    add(file, node, group, fields.id ?? key, kind, fields, locations);
  }
}

function extractFile(file, source) {
  const ast = acorn.parse(source, { sourceType: "module", ecmaVersion: "latest", locations: true });
  fileIndex.push({ path: file, sha256: crypto.createHash("sha256").update(source).digest("hex") });
  for (const statement of ast.body) {
    const node = statement.type === "ExportNamedDeclaration" ? statement.declaration : statement;
    if (!node) continue;
    if (file.endsWith("/currency.js") && node.expression?.type === "AssignmentExpression") {
      const left = node.expression.left;
      if (left?.object?.name === "Currency" && left.property?.name) add(file, node, "currencies", left.property.name, "currency");
    }
    const classMatch = node.type === "ClassDeclaration" && node.id.name.match(/^(.+)AutobuyerState$/);
    if (file.includes("/autobuyers/") && classMatch && !["Intervaled", "Upgradeable"].includes(classMatch[1])) {
      const locations = Object.fromEntries(node.body.body.map(method => [method.key.name, {
        line: method.loc.start.line, type: method.kind,
      }]));
      add(file, node, "autobuyers", classMatch[1], "automation", {}, locations);
    }
    if (node.type !== "VariableDeclaration") continue;
    for (const declaration of node.declarations) {
      const kind = tables.get(declaration.id.name);
      if (kind && (file.includes("/secret-formula/") || declaration.id.name === "ReplicantiUpgrade")) {
        extractTable(file, declaration.id.name, declaration.init, kind);
      }
      if (file.includes("/secret-formula/celestials/") && declaration.init?.type === "ObjectExpression") {
        for (const property of declaration.init.properties) {
          const group = `${declaration.id.name}.${propertyName(property)}`;
          if (tables.has(group)) extractTable(file, group, property.value, tables.get(group));
        }
      }
      if (file.includes("/dimensions/") && declaration.init?.callee?.property?.name === "createAccessor") {
        for (let tier = 1; tier <= 8; tier++) add(file, declaration, declaration.id.name, tier, "generator", { tier });
      }
      if (declaration.id.name === "DarkMatterDimension" && file.endsWith("/dark-matter-dimension.js")) {
        for (let tier = 1; tier <= 4; tier++) add(file, declaration, declaration.id.name, tier, "generator", { tier });
      }
    }
  }
}

for (const file of [...walk("src/core"), "src/game.js"].filter(file => file.endsWith(".js"))) {
  extractFile(file, fs.readFileSync(path.join(sourceRoot, file), "utf8"));
}
const groupCounts = candidates.reduce((result, entry) => {
  result[entry.group] = (result[entry.group] ?? 0) + 1;
  return result;
}, {});
if (new Set(candidates.map(record => record.id)).size !== candidates.length) throw new Error("Duplicate candidate ID");
process.stdout.write(JSON.stringify({
  game_id: "ad", reference_commit: commit, observed_on: "2026-12-10", population_total: null,
  candidate_count: candidates.length, group_counts: groupCounts, file_index: fileIndex, candidates,
}, null, 2) + "\n");
