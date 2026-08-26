import React, { useState, useRef, useEffect } from 'react';
import {
  Bot, Send, Sparkles, User as UserIcon, HelpCircle, ShieldCheck
} from 'lucide-react';
import { copilotApi } from '../services/api';
import type { CopilotResponse } from '../types';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';

interface ChatMessage {
  id: string;
  sender: 'user' | 'copilot';
  content?: string;
  response?: CopilotResponse;
  timestamp: Date;
}

const DEFAULT_SUGGESTIONS = [
  'How much did I spend this month?',
  'What are my biggest expenses?',
  'Which subscriptions cost me the most?',
  'How much am I saving?',
  'What is my current financial health score?',
  'Which category increased the most?',
  'How much do I need to save monthly for my goal?',
  'What anomalies or alerts do I have?',
  'Forecast my balance in 3 months'
];

export const CopilotPage: React.FC = () => {
  const [inputQuery, setInputQuery] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Initial welcome greeting
  useEffect(() => {
    const initCopilot = async () => {
      try {
        setIsLoading(true);
        const initialRes = await copilotApi.query('Hello financial summary');
        setMessages([
          {
            id: 'msg-welcome',
            sender: 'copilot',
            response: initialRes,
            timestamp: new Date()
          }
        ]);
      } catch (err) {
        console.error('Failed to initialize copilot:', err);
      } finally {
        setIsLoading(false);
      }
    };
    initCopilot();
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSendQuery = async (queryText: string) => {
    if (!queryText.trim() || isLoading) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      content: queryText.trim(),
      timestamp: new Date()
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputQuery('');
    setIsLoading(true);

    try {
      const copilotRes = await copilotApi.query(queryText.trim());
      const botMsg: ChatMessage = {
        id: `copilot-${Date.now()}`,
        sender: 'copilot',
        response: copilotRes,
        timestamp: new Date()
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err: any) {
      const errorMsg: ChatMessage = {
        id: `copilot-err-${Date.now()}`,
        sender: 'copilot',
        content: `Sorry, I encountered an issue querying the database: ${err.message || 'Unknown error'}`,
        timestamp: new Date()
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="h-[calc(100vh-8rem)] flex flex-col space-y-4 animate-fade-in">
      {/* Top Banner */}
      <div className="flex items-center justify-between pb-2 border-b border-surface-border">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-primary/20 border border-primary/40 text-primary shadow-sm">
            <Bot className="w-5 h-5 text-primary" />
          </div>
          <div>
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              FINsight Copilot
              <Badge variant="primary" size="sm">
                Deterministic Natural Language Engine
              </Badge>
            </h2>
            <p className="text-xs text-slate-400">
              Query your real database records, spending patterns, goals, and forecasts in plain English
            </p>
          </div>
        </div>

        <div className="hidden sm:flex items-center gap-1.5 text-xs text-emerald font-medium">
          <ShieldCheck className="w-4 h-4 text-emerald" />
          <span>Real Database Logic • 0% Hallucination Guarantee</span>
        </div>
      </div>

      {/* Main Conversation Stream */}
      <div className="flex-1 overflow-y-auto space-y-6 pr-2">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex gap-3.5 ${
              msg.sender === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            {msg.sender === 'copilot' && (
              <div className="w-8 h-8 rounded-lg bg-primary/20 border border-primary/40 text-primary flex items-center justify-center shrink-0 mt-1">
                <Sparkles className="w-4 h-4 text-primary" />
              </div>
            )}

            <div
              className={`max-w-2xl rounded-xl p-4.5 space-y-3.5 ${
                msg.sender === 'user'
                  ? 'bg-primary text-white ml-12 rounded-tr-none'
                  : 'bg-surface-card border border-surface-border text-slate-200 mr-12 rounded-tl-none shadow-sm'
              }`}
            >
              {/* User message content */}
              {msg.sender === 'user' && (
                <p className="text-sm font-medium leading-relaxed">{msg.content}</p>
              )}

              {/* Copilot response content */}
              {msg.sender === 'copilot' && (
                <>
                  {msg.content && (
                    <p className="text-sm leading-relaxed text-slate-200">{msg.content}</p>
                  )}

                  {msg.response && (
                    <div className="space-y-4">
                      {/* Text Answer */}
                      <div className="text-sm leading-relaxed text-slate-200 font-normal">
                        {msg.response.answer}
                      </div>

                      {/* Direct Metric Cards */}
                      {msg.response.direct_metrics && msg.response.direct_metrics.length > 0 && (
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 pt-1">
                          {msg.response.direct_metrics.map((metric, mIdx) => (
                            <div
                              key={mIdx}
                              className="p-3 bg-slate-900/90 border border-slate-800 rounded-lg"
                            >
                              <div className="text-[11px] font-medium text-slate-400 truncate">
                                {metric.title}
                              </div>
                              <div className="text-base font-bold font-mono text-white mt-0.5">
                                {metric.value}
                              </div>
                              {metric.subtitle && (
                                <div className="text-[10px] text-slate-400 mt-0.5">
                                  {metric.subtitle}
                                </div>
                              )}
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Data Table */}
                      {msg.response.data_table && msg.response.data_table.length > 0 && (
                        <div className="overflow-x-auto rounded-lg border border-slate-800 bg-slate-900/80">
                          <table className="w-full text-left text-xs">
                            <thead className="bg-slate-950 text-slate-400 border-b border-slate-800">
                              <tr>
                                {Object.keys(msg.response.data_table[0]).map((header) => (
                                  <th key={header} className="py-2 px-3 font-semibold">
                                    {header}
                                  </th>
                                ))}
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-800 text-slate-300 font-mono text-[11px]">
                              {msg.response.data_table.map((row, rIdx) => (
                                <tr key={rIdx} className="hover:bg-slate-800/40">
                                  {Object.values(row).map((cellVal: any, cIdx) => (
                                    <td key={cIdx} className="py-2 px-3 font-sans">
                                      {cellVal}
                                    </td>
                                  ))}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      )}

                      {/* Suggested Follow-up Questions */}
                      {msg.response.suggested_followups && msg.response.suggested_followups.length > 0 && (
                        <div className="pt-2 space-y-1.5">
                          <div className="text-[11px] font-semibold text-slate-400 flex items-center gap-1">
                            <HelpCircle className="w-3 h-3 text-primary" /> Suggested Inquiries:
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {msg.response.suggested_followups.map((sug, sIdx) => (
                              <button
                                key={sIdx}
                                onClick={() => handleSendQuery(sug)}
                                className="text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white px-2.5 py-1 rounded-md border border-slate-700 transition-colors text-left"
                              >
                                {sug}
                              </button>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </>
              )}
            </div>

            {msg.sender === 'user' && (
              <div className="w-8 h-8 rounded-lg bg-slate-800 border border-slate-700 text-slate-200 flex items-center justify-center shrink-0 mt-1">
                <UserIcon className="w-4 h-4" />
              </div>
            )}
          </div>
        ))}

        {isLoading && (
          <div className="flex gap-3 justify-start items-center text-xs text-slate-400">
            <div className="w-8 h-8 rounded-lg bg-primary/20 border border-primary/40 text-primary flex items-center justify-center shrink-0">
              <Sparkles className="w-4 h-4 animate-spin text-primary" />
            </div>
            <div className="bg-surface-card border border-surface-border px-4 py-3 rounded-xl">
              Computing analytical calculations from database...
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Quick Prompts Pills (Above Input) */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
        <span className="text-slate-500 font-semibold uppercase text-[10px] shrink-0">
          Try asking:
        </span>
        {DEFAULT_SUGGESTIONS.slice(0, 5).map((sug) => (
          <button
            key={sug}
            onClick={() => handleSendQuery(sug)}
            className="shrink-0 bg-surface-card hover:bg-surface-hover text-slate-300 hover:text-white px-3 py-1.5 rounded-full border border-surface-border transition-colors truncate max-w-xs"
          >
            {sug}
          </button>
        ))}
      </div>

      {/* Chat Input Bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSendQuery(inputQuery);
        }}
        className="relative flex items-center"
      >
        <input
          type="text"
          placeholder="Ask Copilot anything about your money, subscriptions, goals, or health score..."
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          className="w-full bg-surface-card border border-surface-border rounded-xl pl-4 pr-24 py-3.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary shadow-sm"
        />
        <div className="absolute right-2 flex items-center gap-1.5">
          <Button
            type="submit"
            size="sm"
            disabled={!inputQuery.trim() || isLoading}
            className="h-9 px-3.5 rounded-lg"
          >
            <Send className="w-4 h-4 mr-1" /> Ask
          </Button>
        </div>
      </form>
    </div>
  );
};
