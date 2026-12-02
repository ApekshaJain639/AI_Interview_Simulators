import { useEffect, useMemo, useRef, useState } from 'react';
import { useLocation, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowRight,
  Mic,
  MicOff,
  PhoneOff,
  Send,
  SkipForward,
  Volume2,
  VolumeX,
} from 'lucide-react';
import ChatMessage from '../components/ChatMessage';
import ConfirmDialog from '../components/ConfirmDialog';
import FeedbackCard from '../components/FeedbackCard';
import InterviewTimer from '../components/InterviewTimer';
import RobotMascot from '../components/RobotMascot';
import { useAuth } from '../context/AuthContext';
import { interviewApi } from '../services/api';

export default function InterviewRoom() {
  const { id } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { user } = useAuth();

  const initialSession = location.state?.initialSession;
  const [interview, setInterview] = useState(initialSession?.interview || null);
  const [qas, setQas] = useState(initialSession?.qas || []);
  const [answerText, setAnswerText] = useState('');
  const [loadingSession, setLoadingSession] = useState(!initialSession);
  const [aiBusy, setAiBusy] = useState(false);
  const [busyLabel, setBusyLabel] = useState('AI is thinking…');
  const [error, setError] = useState('');
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [latestFeedback, setLatestFeedback] = useState(null);
  const [pendingNextAction, setPendingNextAction] = useState(null);
  const [confirmEndOpen, setConfirmEndOpen] = useState(false);

  // Voice input (Web Speech API) & Text-to-Speech
  const [listening, setListening] = useState(false);
  const [ttsEnabled, setTtsEnabled] = useState(false);
  const recognitionRef = useRef(null);
  const chatBottomRef = useRef(null);

  const initials = useMemo(
    () =>
      (user?.name || 'ST')
        .split(' ')
        .map((p) => p[0])
        .join('')
        .slice(0, 2)
        .toUpperCase(),
    [user?.name]
  );

  useEffect(() => {
    if (initialSession) return;
    setLoadingSession(true);
    interviewApi
      .getSession(id)
      .then((res) => {
        setInterview(res.data.interview);
        setQas(res.data.qas || []);
        if (res.data.interview?.status === 'completed') {
          navigate(`/report/${id}`, { replace: true });
        }
      })
      .catch((err) => {
        setError(err.response?.data?.error || 'Could not load interview session.');
      })
      .finally(() => setLoadingSession(false));
  }, [id, initialSession, navigate]);

  useEffect(() => {
    chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [qas, aiBusy, latestFeedback]);

  const activePendingQa = useMemo(
    () => qas.find((qa) => !qa.student_answer && !qa.skipped) || null,
    [qas]
  );

  useEffect(() => {
    if (!ttsEnabled || !activePendingQa?.question || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(activePendingQa.question);
    utter.rate = 1.0;
    window.speechSynthesis.speak(utter);
  }, [ttsEnabled, activePendingQa?.id, activePendingQa?.question]);

  const handleToggleVoice = () => {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      setError('Voice dictation is not supported in this browser. Please type your answer.');
      return;
    }

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }

    setError('');
    const recognition = new SpeechRec();
    recognition.lang = 'en-US';
    recognition.continuous = true;
    recognition.interimResults = false;

    recognition.onresult = (event) => {
      let transcript = '';
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        transcript += event.results[i][0].transcript;
      }
      setAnswerText((prev) => `${prev} ${transcript}`.trimStart());
    };
    recognition.onerror = () => {
      setListening(false);
    };
    recognition.onend = () => {
      setListening(false);
    };

    recognitionRef.current = recognition;
    recognition.start();
    setListening(true);
  };

  const advanceToNextOrComplete = async (actionHint) => {
    if (actionHint === 'ready_for_next') {
      setAiBusy(true);
      setBusyLabel('AI is preparing your next question…');
      try {
        const nextRes = await interviewApi.nextQuestion(id);
        setInterview(nextRes.data.interview);
        setQas((prev) => [...prev, nextRes.data.question]);
        setLatestFeedback(null);
        setPendingNextAction(null);
      } catch (err) {
        setError(err.response?.data?.error || 'Could not generate next question.');
      } finally {
        setAiBusy(false);
      }
    } else if (actionHint === 'ready_to_complete') {
      await handleCompleteInterview();
    }
  };

  const handleSubmitAnswer = async (e) => {
    e.preventDefault();
    if (!activePendingQa || aiBusy) return;
    const trimmed = answerText.trim();
    if (!trimmed) {
      setError('Please enter your answer before submitting, or click Skip Question.');
      return;
    }

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
    }

    setError('');
    setAiBusy(true);
    setBusyLabel('AI is evaluating your response…');

    try {
      const res = await interviewApi.submitAnswer(id, {
        question_id: activePendingQa.id,
        answer: trimmed,
      });

      const { answered_qa, evaluation, next_action, next_question, interview: updated } =
        res.data;

      setInterview(updated);
      setQas((prev) => {
        const mapped = prev.map((q) => (q.id === answered_qa.id ? answered_qa : q));
        return next_question ? [...mapped, next_question] : mapped;
      });
      setAnswerText('');

      if (updated.feedback_mode === 'practice') {
        setLatestFeedback(evaluation);
        setPendingNextAction(next_action);
      } else if (next_action === 'ready_for_next' || next_action === 'ready_to_complete') {
        await advanceToNextOrComplete(next_action);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to evaluate your answer.');
    } finally {
      setAiBusy(false);
    }
  };

  const handleSkipQuestion = async () => {
    if (!activePendingQa || aiBusy) return;
    setError('');
    setAiBusy(true);
    setBusyLabel('Skipping question…');
    try {
      const res = await interviewApi.skipQuestion(id);
      const { skipped_qa, next_action, interview: updated } = res.data;
      setInterview(updated);
      setQas((prev) => prev.map((q) => (q.id === skipped_qa.id ? skipped_qa : q)));
      setLatestFeedback(null);
      await advanceToNextOrComplete(next_action);
    } catch (err) {
      setError(err.response?.data?.error || 'Could not skip question.');
    } finally {
      setAiBusy(false);
    }
  };

  const handleCompleteInterview = async () => {
    setConfirmEndOpen(false);
    setAiBusy(true);
    setBusyLabel('Generating your final AI performance report…');
    try {
      await interviewApi.complete(id, { duration_seconds: elapsedSeconds });
      navigate(`/report/${id}`, { replace: true });
    } catch (err) {
      setError(err.response?.data?.error || 'Could not complete interview.');
      setAiBusy(false);
    }
  };

  if (loadingSession) {
    return (
      <div className="min-h-screen flex items-center justify-center surface-app">
        <p className="text-sm text-muted">Loading interview room…</p>
      </div>
    );
  }

  const totalQ = interview?.total_questions || 5;
  const currentQ = interview?.current_question_number || 1;
  const progressPct = Math.min(100, Math.round((currentQ / totalQ) * 100));

  return (
    <div className="min-h-screen flex flex-col lg:flex-row surface-app">
      {/* Left Interview Info Panel matching mockup */}
      <aside className="lg:w-72 bg-[#14172B] text-slate-200 p-6 flex flex-col justify-between gap-6 shrink-0">
        <div className="space-y-6">
          <div className="flex items-center gap-3">
            <RobotMascot size={36} />
            <div>
              <p className="text-sm font-bold text-white">AI Interview Room</p>
              <p className="text-xs text-indigo-300">{interview?.personality} Mode</p>
            </div>
          </div>

          <div className="rounded-2xl bg-white/5 border border-white/10 p-4 space-y-1">
            <p className="text-[11px] uppercase tracking-wider text-slate-400">Elapsed Time</p>
            <InterviewTimer
              running={interview?.status !== 'completed'}
              seconds={elapsedSeconds}
              onTick={setElapsedSeconds}
            />
          </div>

          <div className="space-y-2">
            <div className="flex items-baseline justify-between">
              <span className="text-xs uppercase tracking-wider text-slate-400">Question</span>
              <span className="text-lg font-extrabold text-white">
                {currentQ} / {totalQ}
              </span>
            </div>
            <div className="h-2.5 rounded-full bg-white/10 overflow-hidden">
              <div
                className="h-full bg-indigo-500 rounded-full transition-all duration-500"
                style={{ width: `${progressPct}%` }}
              />
            </div>
            <p className="text-xs text-slate-400">
              {Math.max(0, totalQ - currentQ)} questions remaining
            </p>
          </div>

          <dl className="space-y-3 text-sm border-t border-white/10 pt-4">
            <div>
              <dt className="text-xs text-slate-400">Domain</dt>
              <dd className="font-semibold text-white">{interview?.domain}</dd>
            </div>
            <div>
              <dt className="text-xs text-slate-400">Interview Type</dt>
              <dd className="font-semibold text-white">{interview?.interview_type}</dd>
            </div>
            <div>
              <dt className="text-xs text-slate-400">Difficulty (Adaptive)</dt>
              <dd className="font-semibold text-indigo-300">
                {interview?.current_difficulty || interview?.difficulty}
              </dd>
            </div>
            <div>
              <dt className="text-xs text-slate-400">Feedback Mode</dt>
              <dd className="font-semibold text-white capitalize">
                {interview?.feedback_mode || 'assessment'}
              </dd>
            </div>
          </dl>
        </div>

        <button
          type="button"
          onClick={() => setTtsEnabled((p) => !p)}
          className="w-full py-2.5 px-3 rounded-xl bg-white/8 hover:bg-white/15 text-xs font-semibold flex items-center justify-center gap-2 transition cursor-pointer"
        >
          {ttsEnabled ? (
            <>
              <Volume2 className="w-4 h-4 text-emerald-400" /> Voice Readout On
            </>
          ) : (
            <>
              <VolumeX className="w-4 h-4 text-slate-400" /> Read Questions Aloud
            </>
          )}
        </button>
      </aside>

      {/* Center Chat & Response Area */}
      <div className="flex-1 flex flex-col min-w-0 h-screen">
        <div className="flex-1 overflow-y-auto p-4 sm:p-8 space-y-5">
          {qas.map((qa) => (
            <div key={qa.id} className="space-y-4">
              <ChatMessage
                sender="ai"
                intro={qa.interviewer_intro}
                text={qa.question}
                topic={qa.topic}
                isFollowUp={qa.is_follow_up}
              />
              {(qa.student_answer || qa.skipped) && (
                <ChatMessage
                  sender="student"
                  text={qa.student_answer}
                  skipped={qa.skipped}
                  initials={initials}
                />
              )}
            </div>
          ))}

          {latestFeedback && (
            <div className="space-y-3 pt-2">
              <FeedbackCard evaluation={latestFeedback} />
              {(pendingNextAction === 'ready_for_next' ||
                pendingNextAction === 'ready_to_complete') && (
                <div className="flex justify-end">
                  <button
                    type="button"
                    disabled={aiBusy}
                    onClick={() => advanceToNextOrComplete(pendingNextAction)}
                    className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold flex items-center gap-2 cursor-pointer"
                  >
                    {pendingNextAction === 'ready_to_complete'
                      ? 'Finish & Generate Final Report'
                      : 'Continue to Next Question'}
                    <ArrowRight className="w-4 h-4" />
                  </button>
                </div>
              )}
            </div>
          )}

          {aiBusy && (
            <div className="flex items-center gap-3 text-xs text-muted pl-2">
              <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 animate-ping" />
              <span>{busyLabel}</span>
            </div>
          )}

          <div ref={chatBottomRef} />
        </div>

        {/* Bottom Student Response Input Bar */}
        <div className="border-t border-subtle bg-[var(--bg-card)] p-4 sm:px-8 space-y-3">
          {error && (
            <div
              role="alert"
              className="p-2.5 rounded-xl bg-rose-500/10 border border-rose-500/25 text-rose-600 dark:text-rose-300 text-xs sm:text-sm"
            >
              {error}
            </div>
          )}

          <form onSubmit={handleSubmitAnswer} className="flex items-end gap-2.5">
            <textarea
              rows={2}
              value={answerText}
              onChange={(e) => setAnswerText(e.target.value)}
              disabled={!activePendingQa || aiBusy}
              placeholder={
                activePendingQa
                  ? 'Type your answer here… (Press Submit when ready)'
                  : 'Click Continue above to proceed…'
              }
              className="surface-input flex-1 px-4 py-3 rounded-2xl text-sm resize-none focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <button
              type="submit"
              disabled={!activePendingQa || aiBusy}
              aria-label="Submit answer"
              className="h-12 px-5 rounded-2xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white font-semibold text-sm flex items-center gap-2 transition cursor-pointer shrink-0"
            >
              <Send className="w-4 h-4" />
              <span className="hidden sm:inline">Submit</span>
            </button>
          </form>

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={handleToggleVoice}
                disabled={!activePendingQa || aiBusy}
                className={`px-3.5 py-2 rounded-xl text-xs font-semibold flex items-center gap-1.5 border transition cursor-pointer ${
                  listening
                    ? 'bg-rose-500/15 border-rose-500 text-rose-600 dark:text-rose-300'
                    : 'surface-subtle text-main hover:border-indigo-400'
                }`}
              >
                {listening ? <MicOff className="w-3.5 h-3.5" /> : <Mic className="w-3.5 h-3.5" />}
                {listening ? 'Stop Voice' : 'Voice'}
              </button>

              <button
                type="button"
                onClick={handleSkipQuestion}
                disabled={!activePendingQa || aiBusy}
                className="px-3.5 py-2 rounded-xl text-xs font-semibold surface-subtle text-main hover:opacity-90 flex items-center gap-1.5 disabled:opacity-50 transition cursor-pointer"
              >
                <SkipForward className="w-3.5 h-3.5" /> Skip Question
              </button>
            </div>

            <button
              type="button"
              onClick={() => setConfirmEndOpen(true)}
              disabled={aiBusy}
              className="px-4 py-2 rounded-xl text-xs font-semibold bg-rose-600 hover:bg-rose-700 text-white flex items-center gap-1.5 transition cursor-pointer"
            >
              <PhoneOff className="w-3.5 h-3.5" /> End Interview
            </button>
          </div>
        </div>
      </div>

      <ConfirmDialog
        open={confirmEndOpen}
        title="End this mock interview?"
        description="Your answered questions will be compiled into your final AI Performance Report right away."
        confirmLabel="End & Generate Report"
        cancelLabel="Continue Interview"
        variant="danger"
        onConfirm={handleCompleteInterview}
        onCancel={() => setConfirmEndOpen(false)}
      />
    </div>
  );
}
