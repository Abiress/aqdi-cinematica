import React, { useEffect, useState } from "react";
import ThreePrevizViewport from "./ThreePrevizViewport";

const WORKSPACE_SECTIONS = [
  "Project Command Centre",
  "Film Idea Studio",
  "Story Development",
  "Screenplay Studio",
  "Character Universe",
  "Research Library",
  "Director's Workspace",
  "Storyboard Studio",
  "Previsualization",
  "Casting",
  "Production Design",
  "Production Management",
  "Camera and Shot Management",
  "Media Library",
  "VFX Studio",
  "Animation Studio",
  "Editing Workspace",
  "Sound Studio",
  "Colour and Mastering",
  "Legal and Rights",
  "Finance",
  "Marketing",
  "Distribution",
  "Final QC",
  "Release Centre",
  "Agent Marketplace",
  "Skill Marketplace",
  "AI Model Manager",
  "Provider Configuration",
  "Settings"
] as const;

interface SystemStatus {
  status: string;
  agents_registered: number;
  skills_registered: number;
  providers_configured: number;
  projects_count: number;
}

interface ProjectSummary {
  id: string;
  title: string;
  format: string;
  genre: string;
  currency: string;
  current_stage: string;
}

export default function App() {
  const [dark, setDark] = useState(true);
  const [activeSection, setActiveSection] = useState<string>("Project Command Centre");
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [apiError, setApiError] = useState<string | null>(null);
  const [crewSummary, setCrewSummary] = useState<string | null>(null);

  const runDemoCrew = async () => {
    setCrewSummary("Running 7-agent crew pipeline...");
    try {
      const resp = await fetch("/api/v1/agents/orchestrate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: "The Last Projectionist",
          premise: "An aging projectionist restores a lost reel before the theatre closes.",
          genre: "Drama",
          currency: "INR"
        })
      });
      if (!resp.ok) throw new Error(resp.statusText);
      const data = await resp.json();
      setCrewSummary(`Completed ${data.stages_completed} crew stages (Human approval required: ${String(data.requires_human_approval)})`);
    } catch (e) {
      setCrewSummary(`Crew run failed: ${String(e)}`);
    }
  };

  useEffect(() => {
    Promise.all([
      fetch("/api/v1/system/status").then((r) => (r.ok ? r.json() : Promise.reject(r.statusText))),
      fetch("/api/v1/projects").then((r) => (r.ok ? r.json() : Promise.reject(r.statusText)))
    ])
      .then(([sys, projs]) => {
        setStatus(sys);
        setProjects(projs);
        setApiError(null);
      })
      .catch((err) => setApiError(`Backend unavailable: ${String(err)}`));
  }, []);

  return (
    <div className={dark ? "min-h-screen bg-zinc-950 text-zinc-100" : "min-h-screen bg-zinc-50 text-zinc-900"}>
      <header className="flex items-center justify-between border-b border-zinc-800 px-6 py-4">
        <div>
          <h1 className="text-xl font-bold tracking-wide text-amber-500">AQDI CINEMATICA</h1>
          <p className="text-xs text-zinc-400">From the First Idea to the Final Release</p>
        </div>
        <button
          onClick={() => setDark(!dark)}
          className="rounded border border-zinc-700 px-3 py-1 text-sm hover:border-amber-500"
        >
          {dark ? "Light Theme" : "Dark Theme"}
        </button>
      </header>

      <div className="flex">
        <aside className="w-64 shrink-0 border-r border-zinc-800 p-3 max-h-[calc(100vh-73px)] overflow-y-auto">
          <nav className="space-y-1">
            {WORKSPACE_SECTIONS.map((sec) => (
              <button
                key={sec}
                onClick={() => setActiveSection(sec)}
                className={`block w-full rounded px-3 py-1.5 text-left text-xs font-medium ${
                  activeSection === sec
                    ? "bg-amber-500 text-zinc-950"
                    : "hover:bg-zinc-800/60"
                }`}
              >
                {sec}
              </button>
            ))}
          </nav>
        </aside>

        <main className="flex-1 p-6 space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-semibold">{activeSection}</h2>
            {status && (
              <span className="rounded bg-emerald-500/20 px-2.5 py-1 text-xs text-emerald-400">
                API: {status.status}
              </span>
            )}
          </div>

          {apiError && (
            <div className="rounded border border-amber-500/40 bg-amber-500/10 p-3 text-sm text-amber-400">
              {apiError} (Start API with <code>uvicorn interfaces.api.app:app</code>)
            </div>
          )}

          {status && (
            <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
              <div className="rounded border border-zinc-800 p-4">
                <div className="text-xs text-zinc-400">Registered Agents</div>
                <div className="text-2xl font-bold">{status.agents_registered}</div>
              </div>
              <div className="rounded border border-zinc-800 p-4">
                <div className="text-xs text-zinc-400">Registered Skills</div>
                <div className="text-2xl font-bold">{status.skills_registered}</div>
              </div>
              <div className="rounded border border-zinc-800 p-4">
                <div className="text-xs text-zinc-400">AI Providers</div>
                <div className="text-2xl font-bold">{status.providers_configured}</div>
              </div>
              <div className="rounded border border-zinc-800 p-4">
                <div className="text-xs text-zinc-400">Active Projects</div>
                <div className="text-2xl font-bold">{status.projects_count}</div>
              </div>
            </div>
          )}

          {activeSection === "Previsualization" && (
            <section className="rounded border border-zinc-800 p-4">
              <ThreePrevizViewport />
            </section>
          )}

          <section className="rounded border border-zinc-800 p-4">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-semibold uppercase tracking-wider text-zinc-400">
                Projects
              </h3>
              <button
                onClick={runDemoCrew}
                className="rounded bg-amber-500 px-3 py-1 text-xs font-semibold text-zinc-950 hover:bg-amber-400"
              >
                Run Multi-Agent Crew Pipeline
              </button>
            </div>
            {crewSummary && (
              <p className="mb-3 rounded border border-zinc-800 bg-zinc-900/60 p-2 text-xs text-amber-300">
                {crewSummary}
              </p>
            )}
            {projects.length === 0 ? (
              <p className="text-sm text-zinc-400">
                No projects recorded yet. Create one via CLI or POST /api/v1/projects.
              </p>
            ) : (
              <ul className="space-y-2">
                {projects.map((p) => (
                  <li key={p.id} className="flex items-center justify-between rounded border border-zinc-800 p-3 text-sm">
                    <span>
                      <strong>{p.title}</strong> ({p.format} · {p.genre})
                    </span>
                    <span className="text-xs text-amber-400">{p.current_stage}</span>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </main>
      </div>
    </div>
  );
}
