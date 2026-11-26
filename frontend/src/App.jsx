import React, { useState, useEffect } from 'react';
import { 
  Bot, Search, Sparkles, Activity, BarChart3, Send, CheckCircle2, 
  Layers, ArrowRight, RefreshCw, Briefcase, MapPin, DollarSign, 
  Terminal, ShieldCheck, Cpu, Code2, User, ChevronRight, AlertCircle, Play
} from 'lucide-react';

const API_BASE = '';

export default function App() {
  const [activeTab, setActiveTab] = useState('agent');
  const [candidates, setCandidates] = useState([]);
  const [selectedCandidateId, setSelectedCandidateId] = useState('cand-01');
  const [systemStats, setSystemStats] = useState({ total_jobs_indexed: 12, service: 'Affinix', status: 'healthy' });

  useEffect(() => {
    fetchCandidates();
    fetchHealth();
  }, []);

  const fetchHealth = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/health`);
      if (res.ok) {
        const data = await res.json();
        setSystemStats(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchCandidates = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/candidates`);
      if (res.ok) {
        const data = await res.json();
        setCandidates(data);
        if (data.length > 0 && !selectedCandidateId) {
          setSelectedCandidateId(data[0].id);
        }
      }
    } catch (err) {
      console.error(err);
    }
  };

  const activeCandidate = candidates.find(c => c.id === selectedCandidateId) || candidates[0];

  return (
    <div className="min-h-screen bg-[#09090b] text-zinc-100 flex flex-col font-sans">
      {/* Top Navbar */}
      <header className="border-b border-zinc-800/90 bg-[#111116]/95 backdrop-blur sticky top-0 z-50 px-6 py-3.5 flex items-center justify-between shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-[#E4002B] via-rose-600 to-red-500 flex items-center justify-center shadow-lg shadow-red-600/30">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-extrabold text-lg tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-white via-zinc-200 to-zinc-400">
                Affinix
              </span>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full bg-red-950/60 text-red-400 border border-red-800/60">
                Enterprise AI
              </span>
            </div>
            <p className="text-xs text-zinc-400 hidden sm:block">
              Autonomous LLM Agents, Semantic Search & Match Recommender
            </p>
          </div>
        </div>

        {/* Candidate Selector & Status */}
        <div className="flex items-center gap-4">
          <div className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-zinc-900 border border-zinc-800 text-xs text-zinc-300">
            <div className="w-2 h-2 rounded-full bg-[#E4002B] animate-pulse" />
            <span>Index: <strong className="text-white">{systemStats.total_jobs_indexed} Jobs</strong></span>
            <span className="text-zinc-600">•</span>
            <span className="text-zinc-400">BM25 + Dense RRF</span>
          </div>

          <div className="flex items-center gap-2 bg-zinc-900 border border-zinc-800 rounded-lg px-2.5 py-1">
            <User className="w-3.5 h-3.5 text-[#E4002B]" />
            <select 
              value={selectedCandidateId} 
              onChange={(e) => setSelectedCandidateId(e.target.value)}
              className="bg-transparent text-xs text-zinc-200 font-medium focus:outline-none cursor-pointer"
            >
              {candidates.map(c => (
                <option key={c.id} value={c.id} className="bg-zinc-900 text-white">
                  {c.full_name} ({c.preferred_role})
                </option>
              ))}
            </select>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="border-b border-zinc-800/70 bg-[#0d0d12] px-6 py-2 flex items-center gap-2 overflow-x-auto">
        <TabButton 
          active={activeTab === 'agent'} 
          onClick={() => setActiveTab('agent')}
          icon={<Bot className="w-4 h-4" />}
          label="Agent Copilot"
          badge="Autonomous"
        />
        <TabButton 
          active={activeTab === 'search'} 
          onClick={() => setActiveTab('search')}
          icon={<Search className="w-4 h-4" />}
          label="Semantic Search"
          badge="Hybrid"
        />
        <TabButton 
          active={activeTab === 'matcher'} 
          onClick={() => setActiveTab('matcher')}
          icon={<Sparkles className="w-4 h-4" />}
          label="Personalized Match"
          badge="Reranker"
        />
        <TabButton 
          active={activeTab === 'ingest'} 
          onClick={() => setActiveTab('ingest')}
          icon={<Activity className="w-4 h-4" />}
          label="Live Ingestion"
          badge="Stream"
        />
        <TabButton 
          active={activeTab === 'evals'} 
          onClick={() => setActiveTab('evals')}
          icon={<BarChart3 className="w-4 h-4" />}
          label="LLM Evaluation"
          badge="MRR / NDCG"
        />
      </nav>

      {/* Main Content Area */}
      <main className="flex-1 p-6 max-w-7xl w-full mx-auto">
        {activeTab === 'agent' && <AgentView candidate={activeCandidate} onNavigateToJob={() => setActiveTab('search')} />}
        {activeTab === 'search' && <SearchView candidateId={selectedCandidateId} />}
        {activeTab === 'matcher' && <MatcherCandidateView candidate={activeCandidate} onReloadCandidates={fetchCandidates} />}
        {activeTab === 'ingest' && <IngestStreamView onJobIngested={fetchHealth} />}
        {activeTab === 'evals' && <EvaluationView />}
      </main>
    </div>
  );
}

function TabButton({ active, onClick, icon, label, badge }) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-2.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all whitespace-nowrap ${
        active 
          ? 'bg-red-500/15 text-[#E4002B] border border-red-500/40 shadow-sm shadow-red-500/15' 
          : 'text-zinc-400 hover:text-zinc-200 hover:bg-zinc-800/40 border border-transparent'
      }`}
    >
      {icon}
      <span>{label}</span>
      {badge && (
        <span className={`text-[9px] px-1.5 py-0.2 rounded font-mono ${active ? 'bg-red-950/60 text-red-300 border border-red-800/50' : 'bg-zinc-800 text-zinc-400'}`}>
          {badge}
        </span>
      )}
    </button>
  );
}

function AgentView({ candidate, onNavigateToJob }) {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: `Hello! I am Affinix Copilot, your autonomous career matching agent. I can retrieve opportunities across our hybrid index, compute multi-dimensional fit scores, extract technical skill taxonomies, and draft personalized outreach pitches with memory of your career preferences.`
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [lastTrace, setLastTrace] = useState(null);
  const [activeMemory, setActiveMemory] = useState([]);

  const quickPrompts = [
    "Find remote Senior AI engineer roles with LLM agents",
    "Calculate match score for job-ai-01",
    "Draft a personalized outreach pitch for job-ai-01",
    "Recommend learning roadmap for missing skills"
  ];

  const handleSend = async (textToSend) => {
    const text = textToSend || input;
    if (!text.trim() || loading) return;

    const userMsg = { role: 'user', content: text };
    setMessages(prev => [...prev, userMsg]);
    if (!textToSend) setInput('');
    setLoading(true);

    try {
      const res = await fetch(`${API_BASE}/api/agent/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          candidate_id: candidate?.id || 'cand-01',
          message: text
        })
      });

      if (res.ok) {
        const data = await res.json();
        setSessionId(data.session_id);
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: data.reply,
          tool_calls: data.tool_calls
        }]);
        setLastTrace({
          reasoning: data.structured_reasoning,
          tools: data.tool_calls
        });
        setActiveMemory(data.active_memory || []);
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Encountered an issue executing request. Please check backend connection.'
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 h-[calc(100vh-170px)]">
      {/* Chat Area */}
      <div className="lg:col-span-7 flex flex-col bg-[#111116] border border-zinc-800 rounded-2xl overflow-hidden shadow-xl">
        <div className="px-5 py-3 border-b border-zinc-800/80 bg-zinc-900/80 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Bot className="w-4 h-4 text-[#E4002B]" />
            <span className="text-xs font-bold uppercase tracking-wider text-zinc-200">Affinix AI Agent Session</span>
          </div>
          {sessionId && (
            <span className="text-[10px] font-mono text-zinc-400 bg-zinc-800 px-2 py-0.5 rounded border border-zinc-700">
              ID: {sessionId}
            </span>
          )}
        </div>

        {/* Message Stream */}
        <div className="flex-1 overflow-y-auto p-5 space-y-4 bg-[#0d0d12]">
          {messages.map((m, idx) => (
            <div key={idx} className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {m.role === 'assistant' && (
                <div className="w-7 h-7 rounded-lg bg-red-950/60 border border-red-800/50 flex items-center justify-center shrink-0 mt-0.5">
                  <Bot className="w-4 h-4 text-[#E4002B]" />
                </div>
              )}
              <div className={`max-w-[85%] rounded-2xl p-4 text-sm leading-relaxed ${
                m.role === 'user' 
                  ? 'bg-[#E4002B] text-white rounded-br-none shadow-md shadow-red-600/30' 
                  : 'bg-zinc-900 border border-zinc-800/90 text-zinc-200 rounded-bl-none'
              }`}>
                <div className="whitespace-pre-wrap font-sans text-xs sm:text-sm">
                  {m.content}
                </div>
                {m.tool_calls && m.tool_calls.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-zinc-800 flex flex-wrap gap-2">
                    {m.tool_calls.map((t, ti) => (
                      <span key={ti} className="inline-flex items-center gap-1.5 text-[10px] font-mono px-2 py-0.5 rounded bg-zinc-950 text-red-400 border border-red-900/60">
                        <Terminal className="w-3 h-3 text-[#E4002B]" />
                        tool: {t.name}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex gap-3 items-center text-xs text-zinc-400">
              <div className="w-7 h-7 rounded-lg bg-red-950/60 border border-red-800/50 flex items-center justify-center">
                <RefreshCw className="w-3.5 h-3.5 text-[#E4002B] animate-spin" />
              </div>
              <span>Agent selecting tools, querying index, and formulating response...</span>
            </div>
          )}
        </div>

        {/* Quick Prompts */}
        <div className="px-5 py-2 bg-zinc-900/70 border-t border-zinc-800/80 flex items-center gap-2 overflow-x-auto">
          <span className="text-[10px] uppercase font-bold text-zinc-500 shrink-0">Suggestions:</span>
          {quickPrompts.map((p, i) => (
            <button
              key={i}
              onClick={() => handleSend(p)}
              className="text-xs bg-zinc-800 hover:bg-zinc-700/80 border border-zinc-700/60 text-zinc-300 px-2.5 py-1 rounded-md whitespace-nowrap transition-colors"
            >
              {p}
            </button>
          ))}
        </div>

        {/* Input Bar */}
        <div className="p-4 bg-[#111116] border-t border-zinc-800">
          <form 
            onSubmit={(e) => { e.preventDefault(); handleSend(); }}
            className="flex items-center gap-2"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask agent to search jobs, compute fit scores, draft outreach pitch..."
              className="flex-1 bg-black border border-zinc-700/80 rounded-xl px-4 py-2.5 text-xs sm:text-sm text-zinc-100 placeholder-zinc-500 focus:outline-none focus:border-[#E4002B] transition-colors"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="bg-[#E4002B] hover:bg-[#C80026] disabled:opacity-50 text-white px-4 py-2.5 rounded-xl text-xs font-semibold transition-all flex items-center gap-1.5 shadow-lg shadow-red-600/30 font-bold"
            >
              <Send className="w-3.5 h-3.5" />
              <span>Send</span>
            </button>
          </form>
        </div>
      </div>

      {/* Agent Trace & Memory Inspector */}
      <div className="lg:col-span-5 flex flex-col gap-4 overflow-y-auto">
        {/* Tool Call & Structured Reasoning Card */}
        <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-5 shadow-xl">
          <div className="flex items-center gap-2 mb-3 pb-3 border-b border-zinc-800">
            <Terminal className="w-4 h-4 text-[#E4002B]" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-200">
              Agent Execution & Reasoning Trace
            </h3>
          </div>

          {lastTrace ? (
            <div className="space-y-4">
              <div>
                <span className="text-[10px] uppercase font-bold text-zinc-500 block mb-1">Detected Intent</span>
                <div className="text-xs font-mono text-red-400 bg-red-950/40 border border-red-800/50 px-2.5 py-1.5 rounded-lg font-semibold">
                  {lastTrace.reasoning?.intent || 'general'}
                </div>
              </div>

              <div>
                <span className="text-[10px] uppercase font-bold text-zinc-500 block mb-1">Reasoning Plan</span>
                <ul className="text-xs text-zinc-300 space-y-1 list-disc list-inside bg-zinc-950 p-2.5 rounded-lg border border-zinc-800">
                  {lastTrace.reasoning?.plan?.map((step, si) => (
                    <li key={si}>{step}</li>
                  ))}
                </ul>
              </div>

              <div>
                <span className="text-[10px] uppercase font-bold text-zinc-500 block mb-1">Executed Tools ({lastTrace.tools?.length || 0})</span>
                <div className="space-y-2">
                  {lastTrace.tools?.map((tool, ti) => (
                    <div key={ti} className="bg-black border border-zinc-800 rounded-lg p-2.5 text-xs font-mono">
                      <div className="flex items-center justify-between text-red-400 font-semibold mb-1">
                        <span>call: {tool.name}</span>
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
                      </div>
                      <div className="text-zinc-400 text-[11px] mb-1">
                        args: {JSON.stringify(tool.arguments)}
                      </div>
                      <details className="mt-1">
                        <summary className="text-[10px] text-zinc-500 hover:text-zinc-300 cursor-pointer">View Structured Output</summary>
                        <pre className="mt-1 p-2 bg-zinc-950 border border-zinc-800 rounded text-[10px] text-zinc-300 overflow-x-auto max-h-36">
                          {JSON.stringify(tool.output, null, 2)}
                        </pre>
                      </details>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="py-8 text-center text-xs text-zinc-500">
              No tool calls yet in this session. Ask the agent a question to observe autonomous tool dispatching.
            </div>
          )}
        </div>

        {/* Candidate Context & Memory Store */}
        <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-5 shadow-xl">
          <div className="flex items-center justify-between mb-3 pb-3 border-b border-zinc-800">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-200">
                Candidate Episodic Memory
              </h3>
            </div>
            <span className="text-[10px] text-zinc-400 font-mono">
              Profile: {candidate?.full_name || 'Active'}
            </span>
          </div>

          <div className="space-y-3">
            <div className="bg-zinc-950 p-3 rounded-lg border border-zinc-800 text-xs">
              <div className="text-zinc-400 mb-1">Target Role: <strong className="text-zinc-100">{candidate?.preferred_role}</strong></div>
              <div className="text-zinc-400 mb-1">Experience: <strong className="text-zinc-100">{candidate?.years_experience} Years</strong></div>
              <div className="text-zinc-400 mb-1">Work Mode: <strong className="text-zinc-100">{candidate?.preferred_work_mode}</strong></div>
              <div className="text-zinc-400">Target Salary: <strong className="text-zinc-100">${candidate?.expected_salary?.toLocaleString()}</strong></div>
            </div>

            <div>
              <span className="text-[10px] uppercase font-bold text-zinc-500 block mb-1.5">Persisted Preferences</span>
              {activeMemory.length > 0 ? (
                <div className="space-y-1.5">
                  {activeMemory.map((mem, mi) => (
                    <div key={mi} className="flex items-center justify-between bg-zinc-950 px-3 py-1.5 rounded-lg border border-zinc-800 text-xs">
                      <span className="font-mono text-zinc-400">{mem.memory_key}:</span>
                      <span className="text-red-400 font-semibold">{mem.memory_value}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-xs text-zinc-500 py-2">
                  No custom constraints stored yet. Say e.g. "I only want remote roles" to test memory persistence.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function SearchView({ candidateId }) {
  const [query, setQuery] = useState('AI engineer');
  const [mode, setMode] = useState('hybrid');
  const [seniority, setSeniority] = useState('');
  const [workMode, setWorkMode] = useState('');
  const [minSalary, setMinSalary] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    handleSearch();
  }, [mode, seniority, workMode]);

  const handleSearch = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/search`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: query || 'software engineer',
          mode,
          seniority: seniority || null,
          work_mode: workMode || null,
          min_salary: minSalary ? parseInt(minSalary) : null,
          candidate_id: candidateId,
          limit: 12
        })
      });

      if (res.ok) {
        const data = await res.json();
        setResults(data.results || []);
        setTotal(data.total || 0);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Search Header Bar */}
      <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-6 shadow-xl">
        <form onSubmit={(e) => { e.preventDefault(); handleSearch(); }} className="flex flex-col md:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-zinc-500 absolute left-3.5 top-3.5" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search by keywords, tech stack, or natural language query (e.g. distributed systems Go Kafka)..."
              className="w-full bg-black border border-zinc-700/80 rounded-xl pl-10 pr-4 py-3 text-sm text-zinc-100 placeholder-zinc-500 focus:outline-none focus:border-[#E4002B] transition-colors"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="bg-[#E4002B] hover:bg-[#C80026] text-white px-6 py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all flex items-center justify-center gap-2 shadow-lg shadow-red-600/30"
          >
            {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
            <span>Search Jobs</span>
          </button>
        </form>

        {/* Filter Row */}
        <div className="mt-4 pt-4 border-t border-zinc-800 flex flex-wrap items-center justify-between gap-4">
          {/* Mode Selector */}
          <div className="flex items-center gap-1.5 bg-black p-1 rounded-xl border border-zinc-800">
            <button
              onClick={() => setMode('hybrid')}
              className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                mode === 'hybrid' ? 'bg-[#E4002B] text-white shadow-xs' : 'text-zinc-400 hover:text-white'
              }`}
            >
              Hybrid RRF
            </button>
            <button
              onClick={() => setMode('semantic')}
              className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                mode === 'semantic' ? 'bg-[#E4002B] text-white shadow-xs' : 'text-zinc-400 hover:text-white'
              }`}
            >
              Semantic Dense
            </button>
            <button
              onClick={() => setMode('bm25')}
              className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                mode === 'bm25' ? 'bg-[#E4002B] text-white shadow-xs' : 'text-zinc-400 hover:text-white'
              }`}
            >
              BM25 Keyword
            </button>
          </div>

          {/* Faceted Filters */}
          <div className="flex flex-wrap items-center gap-3">
            <select
              value={seniority}
              onChange={(e) => setSeniority(e.target.value)}
              className="bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-1.5 text-xs text-zinc-300 focus:outline-none focus:border-[#E4002B]"
            >
              <option value="">All Seniorities</option>
              <option value="Junior">Junior</option>
              <option value="Mid">Mid</option>
              <option value="Senior">Senior</option>
              <option value="Staff">Staff</option>
              <option value="Lead">Lead</option>
            </select>

            <select
              value={workMode}
              onChange={(e) => setWorkMode(e.target.value)}
              className="bg-zinc-900 border border-zinc-800 rounded-lg px-3 py-1.5 text-xs text-zinc-300 focus:outline-none focus:border-[#E4002B]"
            >
              <option value="">All Work Modes</option>
              <option value="Remote">Remote</option>
              <option value="Hybrid">Hybrid</option>
              <option value="Onsite">Onsite</option>
            </select>
          </div>
        </div>
      </div>

      {/* Results Header */}
      <div className="flex items-center justify-between text-xs text-zinc-400">
        <span>Found <strong className="text-zinc-100">{total}</strong> jobs ranked by {mode.toUpperCase()} + Personalized Fit</span>
      </div>

      {/* Results Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {results.map((r, i) => (
          <div key={i} className="bg-[#111116] border border-zinc-800/90 hover:border-zinc-700 rounded-2xl p-5 transition-all shadow-md flex flex-col justify-between">
            <div>
              <div className="flex items-start justify-between gap-3 mb-2">
                <div>
                  <h3 className="font-bold text-base text-zinc-100">{r.job.title}</h3>
                  <p className="text-xs font-semibold text-[#E4002B]">{r.job.company}</p>
                </div>
                <div className="flex flex-col items-end">
                  <span className="text-xs font-mono font-bold px-2 py-0.5 rounded-full bg-red-950/50 text-red-400 border border-red-800/60">
                    {Math.round(r.score * 100)}% Fit
                  </span>
                  <span className="text-[10px] text-zinc-500 font-mono mt-0.5">ID: {r.job.id}</span>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2 mb-3 text-xs text-zinc-400">
                <span className="flex items-center gap-1 bg-zinc-900 px-2 py-0.5 rounded border border-zinc-800">
                  <Briefcase className="w-3 h-3 text-zinc-400" />
                  {r.job.seniority_level}
                </span>
                <span className="flex items-center gap-1 bg-zinc-900 px-2 py-0.5 rounded border border-zinc-800">
                  <MapPin className="w-3 h-3 text-zinc-400" />
                  {r.job.work_mode} ({r.job.location})
                </span>
                <span className="flex items-center gap-1 bg-zinc-900 px-2 py-0.5 rounded border border-zinc-800">
                  <DollarSign className="w-3 h-3 text-emerald-400 font-semibold" />
                  ${r.job.salary_min.toLocaleString()} - ${r.job.salary_max.toLocaleString()}
                </span>
              </div>

              <p className="text-xs text-zinc-300 line-clamp-2 mb-4 leading-relaxed">
                {r.job.description}
              </p>

              {/* Skills Tags */}
              <div className="flex flex-wrap gap-1.5 mb-4">
                {r.job.skills.map((sk, ski) => {
                  const isMatched = r.breakdown?.matched_skills?.includes(sk.toLowerCase());
                  return (
                    <span 
                      key={ski} 
                      className={`text-[10px] font-mono px-2 py-0.5 rounded ${
                        isMatched 
                          ? 'bg-red-950/60 text-red-300 border border-red-800/60 font-semibold' 
                          : 'bg-zinc-900 text-zinc-400 border border-zinc-800'
                      }`}
                    >
                      {sk}
                    </span>
                  );
                })}
              </div>
            </div>

            {r.breakdown && (
              <div className="pt-3 border-t border-zinc-800 text-[11px] text-zinc-400 bg-black/40 p-2.5 rounded-lg border border-zinc-850">
                <div className="flex justify-between mb-1">
                  <span>Skill Overlap: <strong className="text-zinc-200">{Math.round(r.breakdown.skill_overlap_score * 100)}%</strong></span>
                  <span>Exp Fit: <strong className="text-zinc-200">{Math.round(r.breakdown.experience_fit_score * 100)}%</strong></span>
                  <span>Salary Fit: <strong className="text-zinc-200">{Math.round(r.breakdown.salary_fit_score * 100)}%</strong></span>
                </div>
                <p className="text-zinc-500 italic mt-1 line-clamp-1">{r.breakdown.reasoning}</p>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function MatcherCandidateView({ candidate, onReloadCandidates }) {
  const [resumeText, setResumeText] = useState(
    "Adnan Rizvi\nAI Systems & Backend Engineer\n3+ years experience building LLM-powered autonomous agents, FastAPI microservices, and semantic retrieval engines with Docker, PostgreSQL, and PyTorch."
  );
  const [parsing, setParsing] = useState(false);
  const [parsedProfile, setParsedProfile] = useState(null);

  const handleParseResume = async () => {
    setParsing(true);
    try {
      const res = await fetch(`${API_BASE}/api/candidates/parse-resume`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ raw_text: resumeText })
      });

      if (res.ok) {
        const data = await res.json();
        setParsedProfile(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setParsing(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Left Column: Active Candidate Profile */}
      <div className="lg:col-span-5 space-y-6">
        <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-6 shadow-xl">
          <div className="flex items-center gap-3 mb-4 pb-4 border-b border-zinc-800">
            <div className="w-12 h-12 rounded-xl bg-red-950/60 border border-red-800/60 flex items-center justify-center shadow-md shadow-red-600/20">
              <User className="w-6 h-6 text-[#E4002B]" />
            </div>
            <div>
              <h2 className="font-bold text-lg text-white">{candidate?.full_name}</h2>
              <p className="text-xs text-zinc-400">{candidate?.headline}</p>
            </div>
          </div>

          <div className="space-y-3 text-xs">
            <div className="flex justify-between py-1 border-b border-zinc-800/60">
              <span className="text-zinc-500">Email</span>
              <span className="font-mono text-zinc-200">{candidate?.email}</span>
            </div>
            <div className="flex justify-between py-1 border-b border-zinc-800/60">
              <span className="text-zinc-500">Years Experience</span>
              <span className="font-bold text-zinc-200">{candidate?.years_experience} Years</span>
            </div>
            <div className="flex justify-between py-1 border-b border-zinc-800/60">
              <span className="text-zinc-500">Preferred Role</span>
              <span className="font-bold text-zinc-200">{candidate?.preferred_role}</span>
            </div>
            <div className="flex justify-between py-1 border-b border-zinc-800/60">
              <span className="text-zinc-500">Preferred Work Mode</span>
              <span className="font-bold text-zinc-200">{candidate?.preferred_work_mode}</span>
            </div>
            <div className="flex justify-between py-1">
              <span className="text-zinc-500">Expected Salary</span>
              <span className="font-bold text-emerald-400">${candidate?.expected_salary?.toLocaleString()}</span>
            </div>
          </div>

          <div className="mt-5 pt-4 border-t border-zinc-800">
            <span className="text-[10px] uppercase font-bold text-zinc-500 block mb-2">Verified Skill Taxonomy</span>
            <div className="flex flex-wrap gap-1.5">
              {candidate?.skills?.map((sk, i) => (
                <span key={i} className="text-xs font-mono bg-zinc-900 border border-zinc-800 text-zinc-300 px-2.5 py-1 rounded-md">
                  {sk.skill_name} <span className="text-[10px] text-[#E4002B] font-semibold">({sk.proficiency})</span>
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Right Column: Freeform Resume Extractor */}
      <div className="lg:col-span-7 bg-[#111116] border border-zinc-800 rounded-2xl p-6 shadow-xl flex flex-col justify-between">
        <div>
          <div className="flex items-center gap-2 mb-3 pb-3 border-b border-zinc-800">
            <Code2 className="w-4 h-4 text-[#E4002B]" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-200">
              AI Resume Parser & Skill Extraction Pipeline
            </h3>
          </div>

          <p className="text-xs text-zinc-400 mb-3">
            Paste raw resume markdown or plain text to run zero-shot technical entity extraction, experience duration estimation, and suggested role categorization.
          </p>

          <textarea
            value={resumeText}
            onChange={(e) => setResumeText(e.target.value)}
            rows={7}
            className="w-full bg-black border border-zinc-800 rounded-xl p-3.5 text-xs font-mono text-zinc-200 placeholder-zinc-600 focus:outline-none focus:border-[#E4002B] transition-colors"
          />

          <div className="mt-3 flex justify-end">
            <button
              onClick={handleParseResume}
              disabled={parsing || !resumeText.trim()}
              className="bg-[#E4002B] hover:bg-[#C80026] disabled:opacity-50 text-white px-5 py-2 rounded-xl text-xs font-bold transition-all flex items-center gap-2 shadow-lg shadow-red-600/30"
            >
              {parsing ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5" />}
              <span>Extract Skills & Profile</span>
            </button>
          </div>
        </div>

        {parsedProfile && (
          <div className="mt-6 pt-5 border-t border-zinc-800 bg-zinc-950 p-4 rounded-xl border border-zinc-800/90">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-bold text-zinc-100">{parsedProfile.full_name}</span>
              <span className="text-[10px] font-mono text-[#E4002B] bg-red-950/60 px-2 py-0.5 rounded border border-red-800/50 font-semibold">
                {parsedProfile.years_experience} Years Estimated Exp
              </span>
            </div>

            <div className="text-xs text-zinc-400 mb-3">{parsedProfile.headline}</div>

            <div className="mb-3">
              <span className="text-[10px] uppercase font-bold text-zinc-500 block mb-1">Extracted Technical Skills</span>
              <div className="flex flex-wrap gap-1.5">
                {parsedProfile.skills.map((s, idx) => (
                  <span key={idx} className="text-[11px] font-mono bg-red-950/40 text-red-300 border border-red-900/50 px-2 py-0.5 rounded font-medium">
                    {s}
                  </span>
                ))}
              </div>
            </div>

            <div>
              <span className="text-[10px] uppercase font-bold text-zinc-500 block mb-1">Recommended Roles</span>
              <div className="flex flex-wrap gap-1.5">
                {parsedProfile.suggested_roles.map((r, idx) => (
                  <span key={idx} className="text-[11px] font-semibold bg-zinc-900 text-zinc-200 border border-zinc-800 px-2.5 py-0.5 rounded">
                    {r}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function IngestStreamView({ onJobIngested }) {
  const [ingesting, setIngesting] = useState(false);
  const [streamEvents, setStreamEvents] = useState([]);
  const [indexStats, setIndexStats] = useState({ total_jobs_indexed: 12 });

  const triggerIngest = async () => {
    setIngesting(true);
    try {
      const res = await fetch(`${API_BASE}/api/jobs/simulate-ingest`, {
        method: 'POST'
      });
      if (res.ok) {
        const data = await res.json();
        const event = {
          time: new Date().toLocaleTimeString(),
          job: data.job,
          total: data.indexed_total
        };
        setStreamEvents(prev => [event, ...prev]);
        setIndexStats({ total_jobs_indexed: data.indexed_total });
        if (onJobIngested) onJobIngested();
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIngesting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-6 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <Activity className="w-5 h-5 text-[#E4002B]" />
            Dynamic Job Ingestion Stream & Real-Time Indexer
          </h2>
          <p className="text-xs text-zinc-400 mt-1 max-w-2xl">
            Simulate a constantly changing jobs index. When new positions arrive, they are instantly normalized, written to SQLite, and incrementally indexed in both BM25 inverted index and dense semantic vector store with zero downtime.
          </p>
        </div>

        <button
          onClick={triggerIngest}
          disabled={ingesting}
          className="bg-[#E4002B] hover:bg-[#C80026] disabled:opacity-50 text-white px-5 py-2.5 rounded-xl text-xs font-bold uppercase tracking-wider transition-all flex items-center gap-2 shadow-lg shadow-red-600/30 shrink-0 font-bold"
        >
          {ingesting ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4 fill-current" />}
          <span>Ingest New Job Stream Event</span>
        </button>
      </div>

      {/* Stream Event Log */}
      <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-6 shadow-xl">
        <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-400 mb-4 pb-3 border-b border-zinc-800 flex items-center justify-between">
          <span>Real-Time Indexing Log</span>
          <span className="text-[10px] text-zinc-500 font-mono">Total Active Jobs: {indexStats.total_jobs_indexed}</span>
        </h3>

        {streamEvents.length > 0 ? (
          <div className="space-y-3">
            {streamEvents.map((evt, i) => (
              <div key={i} className="bg-black border border-zinc-800/90 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
                <div className="flex items-start gap-3">
                  <div className="w-2 h-2 rounded-full bg-[#E4002B] mt-1.5 shrink-0" />
                  <div>
                    <div className="font-bold text-white text-sm">{evt.job.title}</div>
                    <div className="text-zinc-400 font-mono text-[11px]">{evt.job.company} • {evt.job.location} • {evt.job.work_mode}</div>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span className="font-mono text-emerald-400 font-bold">
                    ${evt.job.salary_min?.toLocaleString()} - ${evt.job.salary_max?.toLocaleString()}
                  </span>
                  <span className="text-[10px] font-mono text-zinc-500 bg-zinc-900 px-2 py-0.5 rounded border border-zinc-800">
                    {evt.time}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-12 text-center text-xs text-zinc-500">
            Click "Ingest New Job Stream Event" above to trigger an incoming job update and observe real-time dual index synchronization.
          </div>
        )}
      </div>
    </div>
  );
}

function EvaluationView() {
  const [running, setRunning] = useState(false);
  const [evalResult, setEvalResult] = useState(null);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/eval/history`);
      if (res.ok) {
        const data = await res.json();
        setHistory(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const runEvaluation = async () => {
    setRunning(true);
    try {
      const res = await fetch(`${API_BASE}/api/eval/run?mode=hybrid`, {
        method: 'POST'
      });
      if (res.ok) {
        const data = await res.json();
        setEvalResult(data);
        fetchHistory();
      }
    } catch (err) {
      console.error(err);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Eval Header */}
      <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-6 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-[#E4002B]" />
            Information Retrieval & LLM Generation Benchmark Suite
          </h2>
          <p className="text-xs text-zinc-400 mt-1 max-w-2xl">
            Automated benchmark suite measuring retrieval precision, ranking quality (MRR, NDCG@5), and LLM generation faithfulness across realistic candidate queries with ground-truth labels.
          </p>
        </div>

        <button
          onClick={runEvaluation}
          disabled={running}
          className="bg-[#E4002B] hover:bg-[#C80026] disabled:opacity-50 text-white px-5 py-2.5 rounded-xl text-xs font-bold uppercase tracking-wider transition-all flex items-center gap-2 shadow-lg shadow-red-600/30 shrink-0 font-bold"
        >
          {running ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4 fill-current" />}
          <span>Run Live Benchmark</span>
        </button>
      </div>

      {/* Metrics Cards Grid */}
      {evalResult && (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          <MetricCard label="MRR" value={evalResult.mrr} sub="Mean Reciprocal Rank" />
          <MetricCard label="NDCG@5" value={evalResult.ndcg_at_5} sub="Rank Quality" />
          <MetricCard label="Precision@3" value={evalResult.precision_at_3} sub="Top-3 Accuracy" />
          <MetricCard label="Recall@5" value={evalResult.recall_at_5} sub="Coverage" />
          <MetricCard label="Faithfulness" value={evalResult.faithfulness_score} sub="RAG Grounding" />
          <MetricCard label="Avg Latency" value={`${evalResult.avg_latency_ms}ms`} sub="Inference Speed" />
        </div>
      )}

      {/* Query Results Table */}
      {evalResult && evalResult.details && (
        <div className="bg-[#111116] border border-zinc-800 rounded-2xl p-6 shadow-xl overflow-x-auto">
          <h3 className="text-xs font-bold uppercase tracking-wider text-zinc-300 mb-4 pb-3 border-b border-zinc-800">
            Query-Level Retrieval & Evaluation Breakdown ({evalResult.details.length} Test Cases)
          </h3>
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-zinc-800 text-zinc-400">
                <th className="pb-3 font-semibold">Benchmark Query</th>
                <th className="pb-3 font-semibold">Category</th>
                <th className="pb-3 font-semibold">Retrieved Jobs</th>
                <th className="pb-3 font-semibold">Reciprocal Rank</th>
                <th className="pb-3 font-semibold">NDCG@5</th>
                <th className="pb-3 font-semibold">P@3</th>
                <th className="pb-3 font-semibold">Latency</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-800/80 font-mono text-[11px]">
              {evalResult.details.map((q, idx) => (
                <tr key={idx} className="hover:bg-zinc-900/60">
                  <td className="py-2.5 font-sans font-medium text-zinc-100">{q.query}</td>
                  <td className="py-2.5 text-[#E4002B] font-semibold">{q.category}</td>
                  <td className="py-2.5 text-zinc-400">{q.retrieved.slice(0, 3).join(', ')}</td>
                  <td className="py-2.5 text-emerald-400 font-bold">{q.reciprocal_rank}</td>
                  <td className="py-2.5 text-emerald-400 font-bold">{q.ndcg_at_5}</td>
                  <td className="py-2.5 text-zinc-200">{q.precision_at_3}</td>
                  <td className="py-2.5 text-zinc-500">{q.latency_ms}ms</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

function MetricCard({ label, value, sub }) {
  return (
    <div className="bg-[#111116] border border-zinc-800 rounded-xl p-3.5 shadow-md">
      <span className="text-[10px] uppercase font-bold text-zinc-500 block">{label}</span>
      <div className="text-xl font-bold font-mono text-white mt-1 mb-0.5">{value}</div>
      <span className="text-[10px] text-zinc-400 block">{sub}</span>
    </div>
  );
}
