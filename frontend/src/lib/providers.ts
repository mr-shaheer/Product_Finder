export type ProviderId =
  | "gemini"
  | "groq"
  | "openrouter"
  | "deepseek"
  | "mistral"
  | "together"
  | "openai"
  | "anthropic";

export interface ProviderInfo {
  id: ProviderId;
  label: string;
  keyPlaceholder: string;
  keyUrl: string;
  keyLinkText: string;
  model: string; // fixed backend model
}

export const PROVIDERS: ProviderInfo[] = [
  {
    id: "gemini",
    label: "Google Gemini",
    keyPlaceholder: "AIza...",
    keyUrl: "https://aistudio.google.com/apikey",
    keyLinkText: "Get a free Gemini key",
    model: "gemini-3.5-flash-lite",
  },
  {
    id: "groq",
    label: "Groq",
    keyPlaceholder: "gsk_...",
    keyUrl: "https://console.groq.com/keys",
    keyLinkText: "Get a Groq key",
    model: "qwen-3.8-27b",
  },
  {
    id: "openrouter",
    label: "OpenRouter",
    keyPlaceholder: "sk-or-...",
    keyUrl: "https://openrouter.ai/keys",
    keyLinkText: "Get an OpenRouter key",
    model: "nvidia/nemotron-3-ultra-550b:free",
  },
  {
    id: "deepseek",
    label: "DeepSeek",
    keyPlaceholder: "sk-...",
    keyUrl: "https://platform.deepseek.com/api_keys",
    keyLinkText: "Get a DeepSeek key",
    model: "deepseek-v4.1-flash",
  },
  {
    id: "mistral",
    label: "Mistral",
    keyPlaceholder: "Paste your Mistral key",
    keyUrl: "https://console.mistral.ai/api-keys",
    keyLinkText: "Get a Mistral key",
    model: "mistral-large-4",
  },
  {
    id: "together",
    label: "Together AI",
    keyPlaceholder: "Paste your Together key",
    keyUrl: "https://api.together.ai/settings/api-keys",
    keyLinkText: "Get a Together key",
    model: "meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8",
  },
  {
    id: "openai",
    label: "OpenAI",
    keyPlaceholder: "sk-...",
    keyUrl: "https://platform.openai.com/api-keys",
    keyLinkText: "Get an OpenAI key",
    model: "gpt-5.2-mini",
  },
  {
    id: "anthropic",
    label: "Anthropic",
    keyPlaceholder: "sk-ant-...",
    keyUrl: "https://console.anthropic.com/settings/keys",
    keyLinkText: "Get an Anthropic key",
    model: "claude-4.5-haiku",
  },
];

export function getProvider(id: ProviderId): ProviderInfo {
  return PROVIDERS.find((p) => p.id === id) ?? PROVIDERS[0];
}