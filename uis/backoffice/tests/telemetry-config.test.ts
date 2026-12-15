import { afterEach, describe, expect, it, vi } from "vitest";
import { GET } from "../src/app/telemetry/config.json/route";

afterEach(() => vi.unstubAllEnvs());
describe("telemetry config receiver", () => {
  it("returns a root-relative receiver and unchanged public fields", async () => {
    vi.stubEnv("APP_ENVIRONMENT", "test"); vi.stubEnv("TELEMETRY_ENABLED", "true");
    const response = GET();
    expect(await response.json()).toEqual({enabled:true,endpoint:"/telemetry/events",environment:"test"});
    expect(response.headers.get("Cache-Control")).toBe("no-store");
  });
  it.each(["development", "test", "staging", "production"])("preserves the opt-in gate for %s", async (environment) => {
    vi.stubEnv("APP_ENVIRONMENT", environment); vi.stubEnv("TELEMETRY_ENABLED", "true");
    expect((await GET().json()).enabled).toBe(["development","test"].includes(environment));
    vi.stubEnv("TELEMETRY_ENABLED", "false"); expect((await GET().json()).enabled).toBe(false);
  });
});
