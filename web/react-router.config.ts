import type { Config } from "@react-router/dev/config";

// SPA mode: the FastAPI service owns data; the app is a pure client workspace.
export default { ssr: false } satisfies Config;
