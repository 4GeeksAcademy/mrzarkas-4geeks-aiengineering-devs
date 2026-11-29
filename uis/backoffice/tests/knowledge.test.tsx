import { beforeEach, expect, test, vi } from "vitest";
import { act, fireEvent, render, screen, cleanup } from "@testing-library/react";
import { KnowledgeView } from "@/features/knowledge/query-view";
import { request } from "@/lib/api/client";
import { canQueryKnowledge } from "@/lib/auth/presentation";

const state = vi.hoisted(() => ({session:null as any,disconnect:vi.fn()}));
vi.mock("@/lib/auth/session", () => ({useSession:()=>state}));
vi.mock("@/lib/api/client",async original=>({...await original<typeof import("@/lib/api/client")>(),request:vi.fn()}));
beforeEach(()=>{
  cleanup(); vi.mocked(request).mockReset();
  state.session={id:1,token:"synthetic-memory-token",signal:new AbortController().signal,claims:{role:"admin",area_id:null,clinic_ids:[],jurisdiction_ids:[]}};
});

test("prevents duplicate sends and renders generated text inertly",async()=>{
  let resolve:(v:any)=>void=()=>{};
  vi.mocked(request).mockReturnValue(new Promise(r=>{resolve=r;}));
  const view=render(<KnowledgeView/>);
  fireEvent.change(screen.getByLabelText("Pregunta"),{target:{value:"¿Qué seguros se aceptan?"}});
  const button=screen.getByRole("button",{name:"Consultar"});
  fireEvent.click(button); fireEvent.click(button);
  expect(request).toHaveBeenCalledTimes(1);
  expect(screen.getByText("Buscando información y preparando la respuesta…")).toBeInTheDocument();
  await act(async()=>resolve({answer:"<img src=x onerror=alert(1)>"}));
  expect(screen.getByText("<img src=x onerror=alert(1)>")).toBeInTheDocument();
  expect(view.container.querySelector("img")).toBeNull();
});

test("discards late responses after disconnect",async()=>{
  let resolve:(v:any)=>void=()=>{};
  vi.mocked(request).mockReturnValue(new Promise(r=>{resolve=r;}));
  const view=render(<KnowledgeView/>);
  fireEvent.change(screen.getByLabelText("Pregunta"),{target:{value:"¿Qué seguros se aceptan?"}});
  fireEvent.click(screen.getByRole("button",{name:"Consultar"}));
  state.session=null;view.rerender(<KnowledgeView/>);
  await act(async()=>resolve({answer:"Late educational answer"}));
  expect(screen.queryByText("Late educational answer")).not.toBeInTheDocument();
  expect(screen.queryByLabelText("Pregunta")).not.toBeInTheDocument();
});

test("shows a distinct error and permits manual retry",async()=>{
  vi.mocked(request).mockRejectedValue(new Error("Consulta no disponible"));
  render(<KnowledgeView/>);
  fireEvent.change(screen.getByLabelText("Pregunta"),{target:{value:"¿Qué documentos debo traer?"}});
  fireEvent.click(screen.getByRole("button",{name:"Consultar"}));
  expect(await screen.findByRole("alert")).toHaveTextContent("Consulta no disponible");
  expect(request).toHaveBeenCalledTimes(1);
  expect(screen.getByRole("button",{name:"Consultar"})).toBeEnabled();
});

test("navigation permission is restricted to approved roles and area",()=>{
  const claims={area_id:null,clinic_ids:[],jurisdiction_ids:[]} as any;
  expect(canQueryKnowledge({...claims,role:"admin"})).toBe(true);
  expect(canQueryKnowledge({...claims,role:"technology"})).toBe(true);
  expect(canQueryKnowledge({...claims,role:"responsibleArea",area_id:"00000000-0000-0000-0000-000000000203"})).toBe(true);
  expect(canQueryKnowledge({...claims,role:"responsibleArea",area_id:"other"})).toBe(false);
  expect(canQueryKnowledge({...claims,role:"inventoryAdmin"})).toBe(false);
});
