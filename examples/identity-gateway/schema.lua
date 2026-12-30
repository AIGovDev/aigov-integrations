local typedefs = require "kong.db.schema.typedefs"
return {
  name = "aigov-execute",
  fields = {
    { consumer = typedefs.no_consumer },
    { protocols = typedefs.protocols_http },
    { config = {
      type = "record", fields = {
        { bridge_url = { type = "string", required = true } },
        { bridge_key = { type = "string", required = true, len_min = 32 } },
        { timeout_ms = { type = "integer", default = 5000, between = { 100, 30000 } } },
      }
    } }
  }
}
