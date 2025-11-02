import type React from 'react';
import { useState, useEffect, useRef } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Sidebar } from './Sidebar';
import { FeatureCard } from './FeatureCard';
import { MessageRenderer } from './MessageRenderer';
import { Bot, User, Paperclip, ImageIcon, Globe, Mic, Volume2, MoreVertical } from 'lucide-react';
import { useChat } from '../hooks';

const generateUserId = () => 'user_' + Math.random().toString(36).substr(2, 9);
const validateMessage = (msg: string) => msg.trim().length > 0;

export default function ChatApp() {
  const [input, setInput] = useState('');
  const [userId] = useState(generateUserId());
  const messagesEndRef = useRef<HTMLDivElement>(null);
  
  const { messages, loading, sendMessage, clearChat } = useChat(userId);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(scrollToBottom, [messages]);

  const handleSendMessage = async () => {
    if (!validateMessage(input) || loading) return;
    
    const messageToSend = input.trim();
    setInput('');
    await sendMessage(messageToSend);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !loading) {
      handleSendMessage();
    }
  };



  return (
    <div className="h-screen bg-slate-950 flex overflow-hidden">
      <Sidebar />

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-h-0">
        {/* Header */}
        <div className="border-b border-slate-800 px-8 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-500 rounded-lg flex items-center justify-center">
              <Bot className="w-4 h-4 text-white" />
            </div>
            <div>
              <span className="text-sm font-medium text-white">AgentAPI Assistant</span>
              <div className="flex items-center gap-2 text-xs text-slate-400">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                <span>JSON Workflows Active</span>
              </div>
            </div>
          </div>
          <Button 
            variant="ghost" 
            size="sm" 
            className="text-slate-400 hover:text-white"
            onClick={clearChat}
          >
            <MoreVertical className="w-5 h-5" />
          </Button>
        </div>

        <div className="flex-1 overflow-y-auto bg-slate-950">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center px-8 py-16">
              {/* Gradient Avatar */}
              <div className="mb-8">
                <div className="w-24 h-24 rounded-full bg-gradient-to-br from-pink-400 via-purple-400 to-blue-400 shadow-2xl" />
              </div>

              {/* Greeting */}
              <h1 className="text-4xl font-semibold text-white mb-2 text-center">Welcome to AgentAPI</h1>
              <p className="text-xl text-slate-300 mb-12 text-center">Your JSON-driven conversational API assistant</p>

              {/* Feature Cards */}
              <div className="grid grid-cols-3 gap-4 w-full max-w-4xl">
                <FeatureCard
                  title="Create Enrollment"
                  description="Start a new enrollment workflow with guided parameter collection"
                  icon="📋"
                />
                <FeatureCard
                  title="View States & Policies"
                  description="Browse available states and their associated policy options"
                  icon="🗺️"
                />
                <FeatureCard
                  title="API Workflows"
                  description="Execute JSON-driven API workflows through natural conversation"
                  icon="⚡"
                />
              </div>
            </div>
          ) : (
            <div className="px-8 py-8 space-y-6">

              {messages.map((msg) => (
                <div
                  key={msg.id || msg.timestamp}
                  className={`flex gap-4 animate-in fade-in slide-in-from-bottom-2 duration-300 ${
                    msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'
                  }`}
                >
                  <Avatar className="h-8 w-8 flex-shrink-0">
                    <AvatarFallback
                      className={
                        msg.role === 'user'
                          ? 'bg-gradient-to-br from-purple-500 to-pink-500 text-white'
                          : 'bg-gradient-to-br from-blue-500 to-purple-500 text-white'
                      }
                    >
                      {msg.role === 'user' ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                    </AvatarFallback>
                  </Avatar>
                  <div
                    className={`max-w-xl px-4 py-3 rounded-lg ${
                      msg.role === 'user'
                        ? 'bg-purple-600 text-white rounded-br-none'
                        : 'bg-slate-900 text-slate-100 border border-slate-800 rounded-bl-none'
                    }`}
                  >
                    {msg.role === 'user' ? (
                      <p className="text-sm leading-relaxed text-white">{msg.content}</p>
                    ) : (
                      <div className="text-sm leading-relaxed">
                        <MessageRenderer content={msg.content} />
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="flex gap-4">
                  <Avatar className="h-8 w-8">
                    <AvatarFallback className="bg-gradient-to-br from-blue-500 to-purple-500 text-white">
                      <Bot className="h-4 w-4" />
                    </AvatarFallback>
                  </Avatar>
                  <div className="bg-slate-900 border border-slate-800 px-4 py-3 rounded-lg rounded-bl-none">
                    <div className="flex gap-1.5">
                      <div className="w-2 h-2 bg-slate-600 rounded-full animate-bounce" />
                      <div className="w-2 h-2 bg-slate-600 rounded-full animate-bounce [animation-delay:0.2s]" />
                      <div className="w-2 h-2 bg-slate-600 rounded-full animate-bounce [animation-delay:0.4s]" />
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="border-t border-slate-800 px-6 py-4 bg-slate-950 flex-shrink-0">
          <div className="flex items-end gap-3 max-w-4xl mx-auto">
            <div className="flex-1 relative">
              <div className="flex items-center bg-slate-900 border border-slate-700 rounded-2xl px-4 py-3 focus-within:border-slate-600 transition-colors">
                <Button variant="ghost" size="sm" className="text-slate-500 hover:text-slate-300 p-1 mr-2">
                  <Paperclip className="w-4 h-4" />
                </Button>
                
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && !loading && handleSendMessage()}
                  placeholder="Message AgentAPI..."
                  className="flex-1 bg-transparent text-white placeholder-slate-400 text-sm focus:outline-none min-w-0"
                />
                
                <Button variant="ghost" size="sm" className="text-slate-500 hover:text-slate-300 p-1 ml-2">
                  <Mic className="w-4 h-4" />
                </Button>
              </div>
            </div>
            
            <Button
              onClick={handleSendMessage}
              disabled={!validateMessage(input) || loading}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 text-white rounded-2xl px-4 py-3 transition-colors flex items-center justify-center min-w-[44px] h-[44px]"
            >
              {loading ? (
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              ) : (
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                </svg>
              )}
            </Button>
          </div>

          
          {/* Quick Actions */}
          <div className="flex items-center gap-2 mt-3 max-w-4xl mx-auto">
            <Button
              variant="outline"
              size="sm"
              className="bg-slate-800/50 border-slate-700 text-slate-300 hover:text-white hover:bg-slate-700 text-xs px-3 py-1.5"
              onClick={() => setInput('Create enrollment')}
            >
              📋 Create Enrollment
            </Button>
            <Button
              variant="outline"
              size="sm"
              className="bg-slate-800/50 border-slate-700 text-slate-300 hover:text-white hover:bg-slate-700 text-xs px-3 py-1.5"
              onClick={() => setInput('Show me available states')}
            >
              🗺️ View States
            </Button>
            <Button
              variant="outline"
              size="sm"
              className="bg-slate-800/50 border-slate-700 text-slate-300 hover:text-white hover:bg-slate-700 text-xs px-3 py-1.5"
              onClick={() => setInput('Help me understand workflows')}
            >
              ❓ Help
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}