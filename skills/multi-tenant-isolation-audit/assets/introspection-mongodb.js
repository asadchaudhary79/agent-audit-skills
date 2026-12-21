// Read-only collection introspection for MongoDB.
// Run with:  mongosh "$MONGODB_URI" --quiet --file introspection-mongodb.js
// Prints collection names, estimated counts, indexes, validators and the FIELD NAMES/TYPES of one
// sample document (values are never printed).

function shape(doc, prefix = "") {
  const out = {};
  for (const [k, v] of Object.entries(doc || {})) {
    const key = prefix + k;
    const type = v === null ? "null" : Array.isArray(v) ? "array" : (v && v._bsontype) || typeof v;
    out[key] = type;
    if (type === "object" && v && !v._bsontype) Object.assign(out, shape(v, key + "."));
  }
  return out;
}

const infos = db.getCollectionInfos();
for (const info of infos) {
  const name = info.name;
  if (name.startsWith("system.")) continue;
  const coll = db.getCollection(name);
  const sample = coll.findOne({}, {}) ;
  printjson({
    collection: name,
    type: info.type,
    estimatedCount: coll.estimatedDocumentCount(),
    validator: info.options && info.options.validator ? "present" : "none",
    validationLevel: info.options && info.options.validationLevel,
    indexes: coll.getIndexes().map(i => ({ name: i.name, key: i.key, unique: !!i.unique, partial: !!i.partialFilterExpression })),
    fieldTypes: sample ? shape(sample) : {}
  });
}
