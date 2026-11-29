"use client";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { request } from "@/lib/api/client";
import type { Schema } from "@/lib/api/types";
import { useSession } from "@/lib/auth/session";
import { canQueryKnowledge } from "@/lib/auth/presentation";
import { Alert, Button, PageHeader, Textarea } from "@/components/ui";

export function KnowledgeView() {
  const { session, disconnect } = useSession();
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const busy = useRef(false);
  const generation = useRef(0);
  const controller = useRef<AbortController | null>(null);
  useEffect(() => {
    generation.current++;
    controller.current?.abort();
    busy.current = false;
    setQuestion(""); setAnswer(""); setError(""); setPending(false);
    return () => { generation.current++; controller.current?.abort(); };
  }, [session?.id]);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy.current || !session || !canQueryKnowledge(session.claims) || !question.trim()) return;
    busy.current = true;
    const epoch = generation.current;
    const abort = new AbortController(); controller.current = abort;
    const signal = AbortSignal.any([session.signal, abort.signal]);
    setPending(true); setError(""); setAnswer("");
    try {
      const body: Schema<"KnowledgeQueryRequest"> = {question:question.trim()};
      const result = await request<Schema<"KnowledgeQueryResponse">>("/knowledge/query",session.token,{method:"POST",body,signal,onUnauthorized:disconnect});
      if (generation.current === epoch && !signal.aborted) setAnswer(result.answer);
    } catch (e) {
      if (generation.current === epoch && !signal.aborted) setError(e instanceof Error ? e.message : "No se pudo consultar.");
    } finally {
      if (generation.current === epoch) {busy.current=false;setPending(false);}
    }
  }
  if (!session || !canQueryKnowledge(session.claims)) return <Alert>Tu rol o área no tiene acceso a estas consultas.</Alert>;
  return <>
    <PageHeader title="Base de conocimiento"><p>Consulta las políticas y procedimientos de este ejercicio educativo.</p></PageHeader>
    <section className="panel">
      <p>No incluyas datos personales, identificadores ni información clínica de pacientes.</p>
      <form onSubmit={submit} aria-busy={pending}>
        <Textarea label="Pregunta" name="question" maxLength={512} required rows={4} value={question} disabled={pending} onChange={e=>setQuestion(e.target.value)} hint="Pregunta sobre seguros, citas, referencias o preparación de una primera cita." />
        <Button type="submit" disabled={pending || !question.trim()}>{pending ? "Consultando…" : "Consultar"}</Button>
      </form>
      {pending && <Alert>Buscando información y preparando la respuesta…</Alert>}
      {error && <Alert error>{error}</Alert>}
      {answer && <section aria-label="Respuesta" aria-live="polite"><h2>Respuesta</h2><p style={{whiteSpace:"pre-wrap",overflowWrap:"anywhere"}}>{answer}</p></section>}
    </section>
  </>;
}
