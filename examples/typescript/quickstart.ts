/**
 * OpenAPI Hub TypeScript quickstart (zero external dependencies, native fetch).
 *
 * Run with Node.js 22+:
 *   node examples/typescript/quickstart.ts "prediction markets"
 *   API_HUB_KEY="..." node examples/typescript/quickstart.ts "token price"
 */

const BASE_URL = (process.env.OPENAPIHUB_BASE_URL || "https://openapihub.dev").replace(/\/+$/, "");

interface DiscoverRoute {
  provider: string;
  plane: string;
  method: string;
  path: string;
  full_path: string;
  summary?: string;
}

interface DiscoverStep {
  role: string;
  title: string;
  routes: DiscoverRoute[];
}

interface DiscoverResponse {
  query: string;
  providers: string[];
  pipeline: DiscoverStep[];
}

async function requestJson<T>(
  path: string,
  options: {
    method?: string;
    params?: Record<string, string | number | undefined>;
    body?: unknown;
    apiKey?: string;
  } = {},
): Promise<T> {
  const url = new URL(path, BASE_URL);
  if (options.params) {
    for (const [key, value] of Object.entries(options.params)) {
      if (value !== undefined) {
        url.searchParams.set(key, String(value));
      }
    }
  }

  const headers: Record<string, string> = {
    Accept: "application/json",
    "User-Agent": "openapihub-examples-ts/1.0",
  };
  if (options.apiKey) {
    headers["X-Hub-Key"] = options.apiKey;
  }

  let body: string | undefined;
  if (options.body !== undefined) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(options.body);
  }

  const res = await fetch(url, {
    method: options.method ?? "GET",
    headers,
    body,
  });

  if (!res.ok) {
    const text = await res.text();
    const retryAfter = res.headers.get("retry-after");
    const hint = retryAfter ? ` (Retry-After: ${retryAfter}s)` : "";
    throw new Error(`HTTP ${res.status}${hint} for ${url.pathname}: ${text.slice(0, 300)}`);
  }

  return (await res.json()) as T;
}

async function main(): Promise<void> {
  const query = process.argv[2] || "token price";

  console.log(`==> Discovering routes for query: ${JSON.stringify(query)}`);
  const disc = await requestJson<DiscoverResponse>("/discover", {
    params: { q: query, limit: 3 },
  });

  console.log("Matched providers:", disc.providers);
  for (const step of disc.pipeline ?? []) {
    console.log(`\nStep [${step.role}]: ${step.title}`);
    for (const route of (step.routes ?? []).slice(0, 3)) {
      console.log(
        `  - ${route.method} ${route.full_path} (${route.provider}): ${(route.summary ?? "").slice(0, 90)}`,
      );
    }
  }

  const apiKey = process.env.API_HUB_KEY?.trim();
  if (!apiKey) {
    console.log(
      "\nAPI_HUB_KEY is not set; skipping authenticated calls. " +
        "Get a free key via https://t.me/openapihubot and export API_HUB_KEY.",
    );
    return;
  }

  console.log("\n==> Authenticated POST /batch/tokens (WETH on Base)");
  const snapshot = await requestJson<Record<string, unknown>>("/batch/tokens", {
    method: "POST",
    apiKey,
    body: {
      chain: "base",
      addresses: ["0x4200000000000000000000000000000000000006"],
    },
  });
  console.log(JSON.stringify(snapshot, null, 2).slice(0, 1200));
}

main().catch((err) => {
  console.error("Error:", err instanceof Error ? err.message : String(err));
  process.exit(1);
});
