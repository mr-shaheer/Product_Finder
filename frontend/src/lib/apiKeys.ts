import { PROVIDERS, type ProviderId } from "./providers";

const SETTINGS_KEY = "product-finder:llm-settings:v3";
const LEGACY_SETTINGS_KEY = "product-finder:llm-settings:v2";
const LEGACY_GEMINI_KEY = "product-finder:gemini-key";
const SERPAPI_STORAGE_KEY = "product-finder:serpapi-key";

export interface ApiKeys {
  provider: ProviderId;
  /** One key per provider, so switching providers doesn't lose the others. */
  llmKeys: Partial<Record<ProviderId, string>>;
  serpapi: string;
}

export const EMPTY_KEYS: ApiKeys = {
  provider: "gemini",
  llmKeys: {},
  serpapi: "",
};

export function activeLlmKey(keys: ApiKeys): string {
  return keys.llmKeys[keys.provider] ?? "";
}

function isProviderId(value: unknown): value is ProviderId {
  return typeof value === "string" && PROVIDERS.some((p) => p.id === value);
}

function sanitizeLlmKeys(value: unknown): Partial<Record<ProviderId, string>> {
  if (!value || typeof value !== "object") return {};
  const out: Partial<Record<ProviderId, string>> = {};
  for (const [id, key] of Object.entries(value as Record<string, unknown>)) {
    if (isProviderId(id) && typeof key === "string" && key.trim()) out[id] = key.trim();
  }
  return out;
}

export function loadKeys(): ApiKeys {
  try {
    const serpapi = localStorage.getItem(SERPAPI_STORAGE_KEY) ?? "";
    const raw = localStorage.getItem(SETTINGS_KEY) ?? localStorage.getItem(LEGACY_SETTINGS_KEY);

    if (raw) {
      const parsed = JSON.parse(raw) as Partial<ApiKeys> & { provider?: unknown; llmKeys?: unknown };
      return {
        provider: isProviderId(parsed.provider) ? parsed.provider : "gemini",
        llmKeys: sanitizeLlmKeys(parsed.llmKeys),
        serpapi,
      };
    }

    // Migrate the old single Gemini key.
    const legacy = localStorage.getItem(LEGACY_GEMINI_KEY) ?? "";
    return { ...EMPTY_KEYS, llmKeys: legacy ? { gemini: legacy } : {}, serpapi };
  } catch {
    return { ...EMPTY_KEYS };
  }
}

export function persistKeys(keys: ApiKeys): void {
  try {
    localStorage.setItem(
      SETTINGS_KEY,
      JSON.stringify({
        provider: keys.provider,
        llmKeys: keys.llmKeys,
      })
    );
    if (keys.serpapi) localStorage.setItem(SERPAPI_STORAGE_KEY, keys.serpapi);
    else localStorage.removeItem(SERPAPI_STORAGE_KEY);
    localStorage.removeItem(LEGACY_SETTINGS_KEY);
    localStorage.removeItem(LEGACY_GEMINI_KEY);
  } catch {
    // Storage can be blocked (private mode). Keys then live only in memory.
  }
}