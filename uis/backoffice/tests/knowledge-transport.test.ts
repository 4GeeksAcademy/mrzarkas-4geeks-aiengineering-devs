import { afterEach, expect, test, vi } from "vitest";
import { request, ApiError } from "@/lib/api/client";
import { allowedRoute, forward } from "@/lib/api/forward";

afterEach(()=>vi.unstubAllGlobals());
test("POST knowledge is a read while business writes retain uncertainty",async()=>{
  vi.stubGlobal("fetch",vi.fn().mockRejectedValue(new Error("offline")));
  for(const [path,uncertain] of [["/knowledge/query",false],["/incidents",true]] as const){
    try{await request(path,"synthetic-token",{method:"POST",body:{question:"¿Qué seguros?"}});throw new Error("expected error");}
    catch(e){expect(e).toBeInstanceOf(ApiError);expect((e as ApiError).uncertain).toBe(uncertain);}
  }
});
test("proxy only enables the exact read POST and sanitizes upstream content",async()=>{
  expect(allowedRoute(["knowledge","query"],"POST")).toBe("/knowledge/query");
  expect(allowedRoute(["knowledge","query"],"GET")).toBeNull();
  expect(allowedRoute(["knowledge","setup"],"POST")).toBeNull();
  const old=process.env.APP_ENVIRONMENT;process.env.APP_ENVIRONMENT="test";
  try{
    const r=await forward(new Request("http://test/next/api-core/knowledge/query",{method:"POST",headers:{Authorization:"Bearer synthetic-token"},body:JSON.stringify({question:"¿Qué seguros?"})}),["knowledge","query"],vi.fn().mockResolvedValue(Response.json({detail:"[REDACTED] upstream marker"},{status:503})));
    expect(r.status).toBe(503);expect(await r.text()).not.toContain("REDACTED");expect(r.headers.get("cache-control")).toBe("private, no-store");
  }finally{process.env.APP_ENVIRONMENT=old;}
});
