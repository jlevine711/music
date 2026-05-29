// HTTP Basic Auth gate for the Music Venture CRM (Cloudflare Pages Function).
//
// Runs on EVERY request before any static asset is served. It fails CLOSED:
// if the CRM_PASSWORD secret is not configured on the Pages project, nobody
// gets in (the site returns 503 instead of leaking data).
//
// Configure in Cloudflare:
//   Pages project -> Settings -> Variables and Secrets
//     CRM_PASSWORD = <your password>   (add as a Secret / encrypted)
//     CRM_USER     = justin            (optional; defaults to "justin")
// then redeploy. See DEPLOY.md.

const REALM = "Music Venture CRM";

function challenge(message, status = 401) {
  return new Response(message || "Authentication required.", {
    status,
    headers: {
      "WWW-Authenticate": `Basic realm="${REALM}", charset="UTF-8"`,
      "Content-Type": "text/plain; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}

// Constant-time-ish comparison (compares full length regardless of mismatch
// position, and folds in any length difference) to avoid timing side-channels.
function safeEqual(a, b) {
  const enc = new TextEncoder();
  const x = enc.encode(a);
  const y = enc.encode(b);
  const len = Math.max(x.length, y.length);
  let diff = x.length ^ y.length;
  for (let i = 0; i < len; i++) diff |= (x[i] || 0) ^ (y[i] || 0);
  return diff === 0;
}

export async function onRequest(context) {
  const { request, env, next } = context;

  const expectedPass = env.CRM_PASSWORD;
  if (!expectedPass) {
    return new Response(
      "This site is locked: no CRM_PASSWORD is configured. Set it in the " +
        "Cloudflare Pages project (Settings -> Variables and Secrets) and redeploy.",
      { status: 503, headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" } }
    );
  }
  const expectedUser = env.CRM_USER || "justin";

  const header = request.headers.get("Authorization") || "";
  const [scheme, encoded] = header.split(" ");
  if (scheme !== "Basic" || !encoded) return challenge();

  let decoded;
  try {
    decoded = atob(encoded);
  } catch {
    return challenge("Malformed credentials.");
  }
  const i = decoded.indexOf(":");
  const user = i >= 0 ? decoded.slice(0, i) : decoded;
  const pass = i >= 0 ? decoded.slice(i + 1) : "";

  const userOk = safeEqual(user, expectedUser);
  const passOk = safeEqual(pass, expectedPass);
  if (!(userOk && passOk)) return challenge("Invalid credentials.");

  return next(); // authenticated -> serve the static site
}
