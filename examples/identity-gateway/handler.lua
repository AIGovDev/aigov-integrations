local http = require "resty.http"
local cjson = require "cjson.safe"
local Handler = { PRIORITY = 1000, VERSION = "0.1.0" }

function Handler:access(conf)
  if kong.request.get_method() ~= "POST" then
    return kong.response.exit(405, { error = "method_not_allowed" })
  end
  local auth = kong.request.get_header("Authorization")
  if not auth or not auth:match("^Bearer %S+$") then
    return kong.response.exit(401, { error = "authentication_required" })
  end
  local body, err = kong.request.get_raw_body()
  if err or not body or #body > 4096 then
    return kong.response.exit(400, { error = "invalid_body" })
  end
  local parsed = cjson.decode(body)
  if type(parsed) ~= "table" or type(parsed.reference) ~= "string" then
    return kong.response.exit(400, { error = "invalid_reference" })
  end
  local client = http.new()
  client:set_timeout(conf.timeout_ms)
  local res = client:request_uri(conf.bridge_url, {
    method = "POST", body = cjson.encode({ reference = parsed.reference }),
    headers = { ["Authorization"] = auth, ["Content-Type"] = "application/json",
                ["X-AIGov-Bridge-Key"] = conf.bridge_key },
    ssl_verify = true, keepalive = false
  })
  if not res then
    return kong.response.exit(503, { error = "authorization_unavailable" })
  end
  if res.status ~= 200 then
    return kong.response.exit(res.status == 403 and 403 or 503, { error = "refused" })
  end
  local result = cjson.decode(res.body)
  if type(result) ~= "table" or result.executed ~= true or result.receipt_recorded ~= true then
    -- A missing receipt can mean an effect already occurred. Do not retry automatically.
    return kong.response.exit(409, { error = "reconciliation_required" })
  end
  -- The bridge executes the protected action. Never forward a second copy upstream.
  return kong.response.exit(200, result, { ["Cache-Control"] = "no-store" })
end

return Handler
