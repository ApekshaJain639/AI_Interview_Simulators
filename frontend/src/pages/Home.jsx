import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  Bot,
  CheckCircle2,
  FileText,
  MessageSquareText,
  Mic,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import RobotMascot from '../components/RobotMascot';
import { useAuth } from '../context/AuthContext';

const STEPS = [
  {
    num: '1. Configure',
    desc: 'Choose your domain, experience level, difficulty, and optional resume.',
  },
  {
    num: '2. Start Interview',
    desc: 'Answer dynamic AI questions & contextual follow-ups one at a time.',
  },
  {
    num: '3. Get Feedback',
    desc: 'See strengths, missing concepts, and 5-criteria rubric scores.',
  },
  {
    num: '4. Improve',
    desc: 'Track progress across sessions and follow tailored study plans.',
  },
];

const FEATURES = [
  {
    icon: Bot,
    title: 'Dynamic OpenAI Interviewer',
    desc: 'Powered by the OpenAI Responses API—no static scripts or canned replies.',
  },
  {
    icon: MessageSquareText,
    title: 'Contextual Follow-Up Probes',
    desc: 'Understands incomplete answers and asks targeted follow-up questions in real time.',
  },
  {
    icon: CheckCircle2,
    title: 'Weighted Rubric Scoring',
    desc: 'Evaluates Technical Accuracy, Relevance, Completeness, Clarity, and Communication.',
  },
  {
    icon: FileText,
    title: 'Resume-Personalized Questions',
    desc: 'Upload a PDF resume so the AI asks about your real projects and tech stack.',
  },
  {
    icon: Mic,
    title: 'Voice Dictation Support',
    desc: 'Speak your answers naturally via Web Speech API or type in the chat room.',
  },
  {
    icon: BarChart3,
    title: 'Executive Reports & PDF Export',
    desc: 'Interactive radar/bar/trend charts, improved sample answers, and PDF downloads.',
  },
];

const RUBRIC = [
  { label: 'Technical Accuracy', weight: '35%', color: 'bg-indigo-600' },
  { label: 'Relevance', weight: '20%', color: 'bg-emerald-500' },
  { label: 'Completeness', weight: '20%', color: 'bg-sky-500' },
  { label: 'Clarity', weight: '15%', color: 'bg-violet-500' },
  { label: 'Communication', weight: '10%', color: 'bg-amber-500' },
];

export default function Home() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="min-h-screen surface-app flex flex-col">
      <Navbar />

      {/* Hero */}
      <section className="relative overflow-hidden py-14 sm:py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-600 dark:text-indigo-300 text-xs font-semibold">
              <Sparkles className="w-3.5 h-3.5" />
              Powered by OpenAI Responses API & Structured Outputs
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-main leading-[1.1]">
              Your Personal{' '}
              <span className="text-indigo-600 dark:text-indigo-400">
                AI Interview Coach
              </span>
            </h1>

            <p className="text-base sm:text-lg text-muted max-w-2xl leading-relaxed">
              Practice real-world technical, coding, and HR interviews, improve your
              communication, and receive instant AI-powered evaluation with contextual
              follow-ups and detailed performance reports.
            </p>

            <div className="flex flex-wrap items-center gap-4 pt-2">
              <Link
                to={isAuthenticated ? '/setup' : '/register'}
                className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold shadow-lg shadow-indigo-600/25 transition"
              >
                Start Mock Interview <ArrowRight className="w-4 h-4" />
              </Link>
              <a
                href="#features"
                className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl surface-card text-main font-semibold hover:opacity-90 transition"
              >
                Explore Features
              </a>
            </div>
          </div>

          <div className="lg:col-span-5 flex justify-center">
            <div className="surface-card rounded-3xl p-8 relative max-w-sm w-full flex flex-col items-center text-center">
              <RobotMascot size={220} withLaptop />
              <div className="mt-4 w-full rounded-2xl surface-subtle p-3.5 text-left">
                <p className="text-xs font-semibold text-indigo-600 dark:text-indigo-300">
                  Live Contextual Probing
                </p>
                <p className="text-xs text-muted mt-1">
                  “You identified mutability vs immutability—can you explain when a tuple
                  is preferred as a dictionary key?”
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-14 border-t border-subtle bg-[var(--bg-card)]/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-2xl mx-auto mb-10">
            <h2 className="text-2xl sm:text-3xl font-extrabold text-main">How It Works?</h2>
            <p className="text-sm sm:text-base text-muted mt-2">
              Just 4 simple steps to practice and ace your next interview.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {STEPS.map((step) => (
              <div key={step.num} className="surface-card rounded-2xl p-6 space-y-2">
                <span className="inline-block px-3 py-1 rounded-lg bg-indigo-500/12 text-indigo-600 dark:text-indigo-300 text-xs font-bold">
                  {step.num}
                </span>
                <p className="text-sm text-muted leading-relaxed pt-1">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-2xl sm:text-3xl font-extrabold text-main">
              Built for Realistic Interview Preparation
            </h2>
            <p className="text-sm sm:text-base text-muted mt-2">
              Intelligent reasoning, adaptive difficulty, and structured coaching in one
              modern workspace.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {FEATURES.map(({ icon: Icon, title, desc }) => (
              <div key={title} className="surface-card rounded-2xl p-6 space-y-3">
                <div className="w-11 h-11 rounded-xl bg-indigo-500/12 text-indigo-600 dark:text-indigo-300 flex items-center justify-center">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="text-base font-bold text-main">{title}</h3>
                <p className="text-sm text-muted leading-relaxed">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Evaluation Rubric */}
      <section id="evaluation" className="py-14 border-t border-subtle bg-[var(--bg-card)]/50">
        <div className="max-w-4xl mx-auto px-4 sm:px-6">
          <div className="surface-card rounded-3xl p-8 space-y-6">
            <div className="flex items-center gap-3">
              <ShieldCheck className="w-6 h-6 text-indigo-600 dark:text-indigo-400" />
              <div>
                <h2 className="text-xl font-bold text-main">
                  Transparent Backend-Enforced Evaluation Formula
                </h2>
                <p className="text-xs sm:text-sm text-muted">
                  Every response is evaluated semantically across 5 criteria and weighted
                  deterministically on a 0–100 scale.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
              {RUBRIC.map((r) => (
                <div key={r.label} className="surface-subtle rounded-xl p-4 text-center">
                  <div className={`w-2.5 h-2.5 rounded-full ${r.color} mx-auto mb-2`} />
                  <p className="text-xl font-extrabold text-main">{r.weight}</p>
                  <p className="text-xs text-muted mt-1">{r.label}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <footer className="mt-auto py-6 border-t border-subtle text-center text-xs text-muted">
        AI Interview Simulator – Intelligent Mock Interview & Performance Evaluation Platform
      </footer>
    </div>
  );
}
